"""
Unit tests for the InputHandler class.

Tests validation of required fields, handling of missing optional fields,
and unique business ID generation.
"""

import pytest
from src.input_handler import InputHandler, ValidationResult
from src.models import Business


class TestValidationResult:
    """Tests for ValidationResult class."""
    
    def test_valid_result(self):
        """Test creating a valid ValidationResult."""
        result = ValidationResult(is_valid=True)
        assert result.is_valid
        assert result.errors == []
        assert bool(result) is True
    
    def test_invalid_result(self):
        """Test creating an invalid ValidationResult."""
        errors = ["Missing field: name"]
        result = ValidationResult(is_valid=False, errors=errors)
        assert not result.is_valid
        assert result.errors == errors
        assert bool(result) is False
    
    def test_repr(self):
        """Test string representation of ValidationResult."""
        valid_result = ValidationResult(is_valid=True)
        assert "valid=True" in repr(valid_result)
        
        invalid_result = ValidationResult(is_valid=False, errors=["error"])
        assert "valid=False" in repr(invalid_result)
        assert "error" in repr(invalid_result)


class TestInputHandler:
    """Tests for InputHandler class."""
    
    @pytest.fixture
    def handler(self):
        """Create an InputHandler instance for testing."""
        return InputHandler()
    
    @pytest.fixture
    def valid_business_data(self):
        """Create valid business data with all required fields."""
        return {
            'name': 'Test Business',
            'address': '123 Main St, City, State 12345',
            'googleMapsUrl': 'https://maps.google.com/test-business',
            'website': 'https://testbusiness.com',
            'phone': '+1-555-0100',
            'email': 'contact@testbusiness.com',
            'category': 'Restaurant'
        }
    
    @pytest.fixture
    def minimal_business_data(self):
        """Create business data with only required fields."""
        return {
            'name': 'Minimal Business',
            'address': '456 Oak Ave, Town, State 67890',
            'googleMapsUrl': 'https://maps.google.com/minimal-business'
        }
    
    def test_validate_business_record_with_all_fields(self, handler, valid_business_data):
        """Test validation passes with all fields present."""
        result = handler.validate_business_record(valid_business_data)
        assert result.is_valid
        assert len(result.errors) == 0
    
    def test_validate_business_record_with_required_fields_only(self, handler, minimal_business_data):
        """Test validation passes with only required fields."""
        result = handler.validate_business_record(minimal_business_data)
        assert result.is_valid
        assert len(result.errors) == 0
    
    def test_validate_business_record_missing_name(self, handler):
        """Test validation fails when name is missing."""
        data = {
            'address': '123 Main St',
            'googleMapsUrl': 'https://maps.google.com/test'
        }
        result = handler.validate_business_record(data)
        assert not result.is_valid
        assert any('name' in error.lower() for error in result.errors)
    
    def test_validate_business_record_missing_address(self, handler):
        """Test validation fails when address is missing."""
        data = {
            'name': 'Test Business',
            'googleMapsUrl': 'https://maps.google.com/test'
        }
        result = handler.validate_business_record(data)
        assert not result.is_valid
        assert any('address' in error.lower() for error in result.errors)
    
    def test_validate_business_record_missing_google_maps_url(self, handler):
        """Test validation fails when googleMapsUrl is missing."""
        data = {
            'name': 'Test Business',
            'address': '123 Main St'
        }
        result = handler.validate_business_record(data)
        assert not result.is_valid
        assert any('googlemapsurl' in error.lower() for error in result.errors)
    
    def test_validate_business_record_empty_required_field(self, handler):
        """Test validation fails when required field is empty string."""
        data = {
            'name': '',
            'address': '123 Main St',
            'googleMapsUrl': 'https://maps.google.com/test'
        }
        result = handler.validate_business_record(data)
        assert not result.is_valid
        assert any('name' in error.lower() for error in result.errors)
    
    def test_validate_business_record_with_additional_fields(self, handler, valid_business_data):
        """Test validation passes with additional fields from scraper."""
        data = valid_business_data.copy()
        data['rating'] = 4.5
        data['reviewCount'] = 123
        data['customField'] = 'custom value'
        
        result = handler.validate_business_record(data)
        assert result.is_valid
    
    def test_process_business_record_success(self, handler, valid_business_data):
        """Test successful processing of valid business data."""
        business = handler.process_business_record(valid_business_data)
        
        assert business is not None
        assert isinstance(business, Business)
        assert business.name == valid_business_data['name']
        assert business.address == valid_business_data['address']
        assert business.googleMapsUrl == valid_business_data['googleMapsUrl']
        assert business.website == valid_business_data['website']
        assert business.phone == valid_business_data['phone']
        assert business.email == valid_business_data['email']
        assert business.category == valid_business_data['category']
    
    def test_process_business_record_generates_id(self, handler, valid_business_data):
        """Test that business ID is generated from name and address."""
        business = handler.process_business_record(valid_business_data)
        
        assert business is not None
        assert business.id is not None
        assert len(business.id) == 16  # SHA256 hash truncated to 16 chars
        assert isinstance(business.id, str)
    
    def test_process_business_record_consistent_id_generation(self, handler):
        """Test that same name+address always generates same ID."""
        data1 = {
            'name': 'Test Business',
            'address': '123 Main St',
            'googleMapsUrl': 'https://maps.google.com/test1'
        }
        data2 = {
            'name': 'Test Business',
            'address': '123 Main St',
            'googleMapsUrl': 'https://maps.google.com/test2'  # Different URL
        }
        
        business1 = handler.process_business_record(data1)
        business2 = handler.process_business_record(data2)
        
        assert business1.id == business2.id
    
    def test_process_business_record_different_ids_for_different_businesses(self, handler):
        """Test that different businesses get different IDs."""
        data1 = {
            'name': 'Business One',
            'address': '123 Main St',
            'googleMapsUrl': 'https://maps.google.com/test1'
        }
        data2 = {
            'name': 'Business Two',
            'address': '456 Oak Ave',
            'googleMapsUrl': 'https://maps.google.com/test2'
        }
        
        business1 = handler.process_business_record(data1)
        business2 = handler.process_business_record(data2)
        
        assert business1.id != business2.id
    
    def test_process_business_record_handles_missing_optional_fields(self, handler, minimal_business_data):
        """Test that missing optional fields are handled gracefully."""
        business = handler.process_business_record(minimal_business_data)
        
        assert business is not None
        assert business.name == minimal_business_data['name']
        assert business.address == minimal_business_data['address']
        assert business.googleMapsUrl == minimal_business_data['googleMapsUrl']
        assert business.website is None
        assert business.phone is None
        assert business.email is None
        assert business.category is None
    
    def test_process_business_record_preserves_additional_fields(self, handler, valid_business_data):
        """Test that additional fields from scraper are preserved."""
        data = valid_business_data.copy()
        data['rating'] = 4.5
        data['reviewCount'] = 123
        data['openingHours'] = '9am-5pm'
        
        business = handler.process_business_record(data)
        
        assert business is not None
        assert business.additionalFields['rating'] == 4.5
        assert business.additionalFields['reviewCount'] == 123
        assert business.additionalFields['openingHours'] == '9am-5pm'
    
    def test_process_business_record_invalid_data(self, handler):
        """Test that invalid data returns None."""
        data = {
            'name': 'Test Business'
            # Missing required fields
        }
        
        business = handler.process_business_record(data)
        assert business is None
    
    def test_process_business_batch_all_valid(self, handler):
        """Test batch processing with all valid records."""
        businesses_data = [
            {
                'name': 'Business 1',
                'address': '123 Main St',
                'googleMapsUrl': 'https://maps.google.com/b1'
            },
            {
                'name': 'Business 2',
                'address': '456 Oak Ave',
                'googleMapsUrl': 'https://maps.google.com/b2'
            },
            {
                'name': 'Business 3',
                'address': '789 Pine Rd',
                'googleMapsUrl': 'https://maps.google.com/b3'
            }
        ]
        
        result = handler.process_business_batch(businesses_data)
        
        assert len(result) == 3
        assert all(isinstance(b, Business) for b in result)
        assert result[0].name == 'Business 1'
        assert result[1].name == 'Business 2'
        assert result[2].name == 'Business 3'
    
    def test_process_business_batch_mixed_valid_invalid(self, handler):
        """Test batch processing with mix of valid and invalid records."""
        businesses_data = [
            {
                'name': 'Valid Business',
                'address': '123 Main St',
                'googleMapsUrl': 'https://maps.google.com/valid'
            },
            {
                'name': 'Invalid Business'
                # Missing required fields
            },
            {
                'name': 'Another Valid',
                'address': '456 Oak Ave',
                'googleMapsUrl': 'https://maps.google.com/valid2'
            }
        ]
        
        result = handler.process_business_batch(businesses_data)
        
        assert len(result) == 2
        assert result[0].name == 'Valid Business'
        assert result[1].name == 'Another Valid'
    
    def test_process_business_batch_empty_list(self, handler):
        """Test batch processing with empty list."""
        result = handler.process_business_batch([])
        assert len(result) == 0
        assert isinstance(result, list)
    
    def test_process_business_batch_all_invalid(self, handler):
        """Test batch processing with all invalid records."""
        businesses_data = [
            {'name': 'Missing fields 1'},
            {'address': 'Missing name'},
            {'googleMapsUrl': 'Missing name and address'}
        ]
        
        result = handler.process_business_batch(businesses_data)
        assert len(result) == 0
    
    def test_process_business_record_case_insensitive_id_generation(self, handler):
        """Test that ID generation is case-insensitive for name and address."""
        data1 = {
            'name': 'Test Business',
            'address': '123 Main Street',
            'googleMapsUrl': 'https://maps.google.com/test1'
        }
        data2 = {
            'name': 'TEST BUSINESS',
            'address': '123 MAIN STREET',
            'googleMapsUrl': 'https://maps.google.com/test2'
        }
        
        business1 = handler.process_business_record(data1)
        business2 = handler.process_business_record(data2)
        
        assert business1.id == business2.id
    
    def test_process_business_record_whitespace_handling_in_id(self, handler):
        """Test that ID generation handles whitespace consistently."""
        data1 = {
            'name': '  Test Business  ',
            'address': '  123 Main St  ',
            'googleMapsUrl': 'https://maps.google.com/test1'
        }
        data2 = {
            'name': 'Test Business',
            'address': '123 Main St',
            'googleMapsUrl': 'https://maps.google.com/test2'
        }
        
        business1 = handler.process_business_record(data1)
        business2 = handler.process_business_record(data2)
        
        # IDs should be the same after stripping whitespace
        assert business1.id == business2.id
