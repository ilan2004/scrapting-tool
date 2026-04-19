"""
Input handler for the Business Age Detection and Scoring Tool.

This module handles validation and processing of business data from the
Google Maps scraper, ensuring required fields are present and generating
unique business identifiers.
"""

import logging
from typing import List, Dict, Any, Optional
from pydantic import ValidationError

from src.models import Business

logger = logging.getLogger(__name__)


class ValidationResult:
    """Result of business record validation."""
    
    def __init__(self, is_valid: bool, errors: Optional[List[str]] = None):
        """
        Initialize validation result.
        
        Args:
            is_valid: Whether the validation passed
            errors: List of validation error messages
        """
        self.is_valid = is_valid
        self.errors = errors or []
    
    def __bool__(self) -> bool:
        """Allow using ValidationResult in boolean context."""
        return self.is_valid
    
    def __repr__(self) -> str:
        """String representation of validation result."""
        if self.is_valid:
            return "ValidationResult(valid=True)"
        return f"ValidationResult(valid=False, errors={self.errors})"


class InputHandler:
    """
    Handles input validation and processing of business data.
    
    This class accepts business data from the Google Maps scraper,
    validates required fields, handles missing optional fields gracefully,
    and generates unique business IDs.
    """
    
    def __init__(self):
        """Initialize the InputHandler."""
        self.logger = logging.getLogger(__name__)
    
    def validate_business_record(self, business_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate a single business record.
        
        Checks that required fields (name, address, googleMapsUrl) are present
        and handles missing optional fields gracefully.
        
        Args:
            business_data: Dictionary containing business data from Google Maps scraper
        
        Returns:
            ValidationResult indicating whether validation passed and any errors
        
        Requirements:
            - 1.1: Accept business data without requiring modifications to scraper
            - 1.4: Handle missing optional fields gracefully
        """
        errors = []
        
        # Check required fields
        required_fields = ['name', 'address', 'googleMapsUrl']
        for field in required_fields:
            if field not in business_data or not business_data[field]:
                errors.append(f"Missing required field: {field}")
        
        # If there are errors, return invalid result
        if errors:
            self.logger.warning(f"Validation failed for business: {errors}")
            return ValidationResult(is_valid=False, errors=errors)
        
        # Try to create Business model to validate data types
        try:
            # Create a copy to avoid modifying original data
            data_copy = business_data.copy()
            
            # Separate known fields from additional fields
            known_fields = ['name', 'address', 'googleMapsUrl', 'website', 
                          'phone', 'email', 'category', 'id']
            additional_fields = {k: v for k, v in data_copy.items() 
                               if k not in known_fields}
            
            # Build Business model data
            business_model_data = {k: v for k, v in data_copy.items() 
                                  if k in known_fields}
            if additional_fields:
                business_model_data['additionalFields'] = additional_fields
            
            # Validate by creating Business instance
            Business(**business_model_data)
            
            self.logger.debug(f"Validation passed for business: {business_data.get('name')}")
            return ValidationResult(is_valid=True)
            
        except ValidationError as e:
            error_messages = [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
            self.logger.warning(f"Validation failed for business: {error_messages}")
            return ValidationResult(is_valid=False, errors=error_messages)
        except Exception as e:
            self.logger.error(f"Unexpected error during validation: {str(e)}")
            return ValidationResult(is_valid=False, errors=[f"Validation error: {str(e)}"])
    
    def process_business_record(self, business_data: Dict[str, Any]) -> Optional[Business]:
        """
        Process and create a Business model from raw business data.
        
        Validates the data and creates a Business instance with a unique ID
        generated from name and address hash.
        
        Args:
            business_data: Dictionary containing business data from Google Maps scraper
        
        Returns:
            Business instance if validation passes, None otherwise
        
        Requirements:
            - 1.1: Accept business data without requiring modifications to scraper
            - 1.4: Handle missing optional fields gracefully
        """
        # Validate the business record
        validation_result = self.validate_business_record(business_data)
        
        if not validation_result.is_valid:
            self.logger.error(
                f"Cannot process invalid business record: {validation_result.errors}"
            )
            return None
        
        try:
            # Create a copy to avoid modifying original data
            data_copy = business_data.copy()
            
            # Separate known fields from additional fields
            known_fields = ['name', 'address', 'googleMapsUrl', 'website', 
                          'phone', 'email', 'category', 'id']
            additional_fields = {k: v for k, v in data_copy.items() 
                               if k not in known_fields}
            
            # Build Business model data
            business_model_data = {k: v for k, v in data_copy.items() 
                                  if k in known_fields}
            if additional_fields:
                business_model_data['additionalFields'] = additional_fields
            
            # Create Business instance (ID will be auto-generated if not provided)
            business = Business(**business_model_data)
            
            self.logger.info(
                f"Successfully processed business: {business.name} (ID: {business.id})"
            )
            return business
            
        except Exception as e:
            self.logger.error(f"Error processing business record: {str(e)}")
            return None
    
    def process_business_batch(self, businesses: List[Dict[str, Any]]) -> List[Business]:
        """
        Process a batch of business records.
        
        Validates and processes multiple business records, skipping invalid ones
        and logging errors for each failure.
        
        Args:
            businesses: List of business data dictionaries from Google Maps scraper
        
        Returns:
            List of successfully processed Business instances
        
        Requirements:
            - 1.1: Accept business data without requiring modifications to scraper
            - 1.4: Handle missing optional fields gracefully
        """
        processed_businesses = []
        failed_count = 0
        
        self.logger.info(f"Processing batch of {len(businesses)} businesses")
        
        for idx, business_data in enumerate(businesses):
            business = self.process_business_record(business_data)
            
            if business is not None:
                processed_businesses.append(business)
            else:
                failed_count += 1
                self.logger.warning(
                    f"Failed to process business at index {idx}: "
                    f"{business_data.get('name', 'Unknown')}"
                )
        
        self.logger.info(
            f"Batch processing complete: {len(processed_businesses)} successful, "
            f"{failed_count} failed"
        )
        
        return processed_businesses
