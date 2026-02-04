"""
Government database query for extracting official business registration dates.

This module implements the GovDBQuery class that queries government business
registration databases (when available) for official registration dates.
This provides the highest confidence age signal (weight=1.0).
"""

from datetime import datetime
from typing import Optional, Dict, Any
import re

from src.base_scraper import BaseScraper
from src.models import Business, AgeSignal, DataSource
from src.config import Config


class GovDBQuery(BaseScraper):
    """
    Scraper for extracting official registration date from government databases.
    
    This scraper queries government business registration databases to find
    official registration dates. This is the most reliable source of business
    age information.
    
    Confidence weight: 1.0 (highest confidence)
    - Official government records
    - Definitive registration date
    - Most reliable indicator of business establishment
    
    Note: Government database access varies by jurisdiction and may require:
    - API keys or credentials
    - Specific business identifiers (EIN, registration number, etc.)
    - Compliance with data access policies
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize GovDBQuery.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        super().__init__(config)
        
        # Government database endpoints (examples - configure based on jurisdiction)
        self.gov_db_endpoints = {
            'us_sec': 'https://www.sec.gov/cgi-bin/browse-edgar',  # US SEC EDGAR
            'uk_companies_house': 'https://api.company-information.service.gov.uk',  # UK Companies House
            # Add more jurisdictions as needed
        }
    
    def get_source_name(self) -> DataSource:
        """
        Get the data source name for this scraper.
        
        Returns:
            DataSource.GOVERNMENT
        """
        return DataSource.GOVERNMENT
    
    def scrape(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape official registration date from government databases.
        
        This method attempts to query available government databases
        for official business registration information.
        
        Note: This is a framework implementation. Actual implementation
        requires:
        1. Jurisdiction identification (from business address)
        2. API credentials for government databases
        3. Business identifiers (EIN, registration number, etc.)
        4. Compliance with data access policies
        
        Args:
            business: Business record.
        
        Returns:
            AgeSignal with official registration date if found, None otherwise.
        """
        try:
            # Determine jurisdiction from business address
            jurisdiction = self._determine_jurisdiction(business.address)
            
            if not jurisdiction:
                self.logger.debug(
                    f"Could not determine jurisdiction for {business.name}"
                )
                return None
            
            # Query appropriate government database
            registration_date = None
            
            if jurisdiction == 'US':
                registration_date = self._query_us_databases(business)
            elif jurisdiction == 'UK':
                registration_date = self._query_uk_databases(business)
            # Add more jurisdictions as needed
            
            if not registration_date:
                self.log_scrape_failure(
                    business=business,
                    error_type="NoRegistrationFound",
                    details=f"No government registration found for jurisdiction: {jurisdiction}"
                )
                return None
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.GOVERNMENT
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.GOVERNMENT,
                date=registration_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'jurisdiction': jurisdiction,
                    'business_name': business.name
                }
            )
            
            self.log_scrape_success(business=business, signal=signal)
            
            return signal
            
        except Exception as e:
            self.log_scrape_failure(
                business=business,
                error_type=type(e).__name__,
                details=str(e)
            )
            return None
    
    def _determine_jurisdiction(self, address: str) -> Optional[str]:
        """
        Determine jurisdiction from business address.
        
        This method analyzes the address to determine which government
        database to query.
        
        Args:
            address: Business address.
        
        Returns:
            Jurisdiction code (e.g., 'US', 'UK', 'CA') or None.
        """
        if not address:
            return None
        
        address_lower = address.lower()
        
        # US state abbreviations and keywords
        us_states = [
            'al', 'ak', 'az', 'ar', 'ca', 'co', 'ct', 'de', 'fl', 'ga',
            'hi', 'id', 'il', 'in', 'ia', 'ks', 'ky', 'la', 'me', 'md',
            'ma', 'mi', 'mn', 'ms', 'mo', 'mt', 'ne', 'nv', 'nh', 'nj',
            'nm', 'ny', 'nc', 'nd', 'oh', 'ok', 'or', 'pa', 'ri', 'sc',
            'sd', 'tn', 'tx', 'ut', 'vt', 'va', 'wa', 'wv', 'wi', 'wy'
        ]
        
        us_keywords = ['usa', 'united states', 'u.s.', 'us']
        
        # Check for US
        for keyword in us_keywords:
            if keyword in address_lower:
                return 'US'
        
        # Check for US state abbreviations
        for state in us_states:
            if re.search(rf'\b{state}\b', address_lower):
                return 'US'
        
        # Check for UK
        uk_keywords = ['uk', 'united kingdom', 'england', 'scotland', 'wales', 'northern ireland']
        for keyword in uk_keywords:
            if keyword in address_lower:
                return 'UK'
        
        # Check for Canada
        ca_keywords = ['canada', 'canadian']
        for keyword in ca_keywords:
            if keyword in address_lower:
                return 'CA'
        
        # Default to US if no clear jurisdiction (can be configured)
        return None
    
    def _query_us_databases(self, business: Business) -> Optional[datetime]:
        """
        Query US government databases for business registration.
        
        Potential sources:
        - SEC EDGAR (for public companies)
        - State Secretary of State databases
        - IRS EIN database (restricted access)
        
        Note: This is a placeholder implementation. Actual implementation
        requires API credentials and business identifiers.
        
        Args:
            business: Business record.
        
        Returns:
            Registration date if found, None otherwise.
        """
        self.logger.debug(
            f"US government database query not fully implemented for {business.name}. "
            "To enable, configure API credentials and business identifiers."
        )
        
        # Placeholder: In production, implement actual API calls
        # Example for SEC EDGAR:
        # - Search by company name
        # - Extract CIK (Central Index Key)
        # - Query company filings
        # - Extract incorporation date from filings
        
        return None
    
    def _query_uk_databases(self, business: Business) -> Optional[datetime]:
        """
        Query UK Companies House for business registration.
        
        UK Companies House provides a public API for company information:
        https://developer.company-information.service.gov.uk/
        
        Note: Requires API key from Companies House.
        
        Args:
            business: Business record.
        
        Returns:
            Registration date if found, None otherwise.
        """
        try:
            # Check if API key is configured
            # In production, this would come from config
            api_key = None  # TODO: Get from config
            
            if not api_key:
                self.logger.debug(
                    "UK Companies House API key not configured. "
                    "To enable, add API key to configuration."
                )
                return None
            
            # Search for company by name
            search_url = (
                f"{self.gov_db_endpoints['uk_companies_house']}/search/companies"
                f"?q={business.name}"
            )
            
            # Make request with API key authentication
            response = self.make_request(
                search_url,
                headers={'Authorization': api_key}
            )
            
            if not response:
                return None
            
            # Parse search results
            data = response.json()
            
            if not data.get('items'):
                return None
            
            # Get first matching company
            company = data['items'][0]
            company_number = company.get('company_number')
            
            if not company_number:
                return None
            
            # Get company details
            company_url = (
                f"{self.gov_db_endpoints['uk_companies_house']}/company/{company_number}"
            )
            
            response = self.make_request(
                company_url,
                headers={'Authorization': api_key}
            )
            
            if not response:
                return None
            
            # Parse company details
            company_data = response.json()
            
            # Extract incorporation date
            date_str = company_data.get('date_of_creation')
            
            if not date_str:
                return None
            
            # Parse date (format: YYYY-MM-DD)
            registration_date = datetime.strptime(date_str, '%Y-%m-%d')
            
            return registration_date
            
        except Exception as e:
            self.logger.debug(f"UK Companies House query failed: {str(e)}")
            return None
    
    def _parse_date_string(self, date_str: str) -> Optional[datetime]:
        """
        Parse date string from government databases.
        
        Args:
            date_str: Date string.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        # Common government database date formats
        formats = [
            '%Y-%m-%d',      # 2023-01-15
            '%Y/%m/%d',      # 2023/01/15
            '%m/%d/%Y',      # 01/15/2023
            '%d/%m/%Y',      # 15/01/2023
            '%B %d, %Y',     # January 15, 2023
            '%b %d, %Y',     # Jan 15, 2023
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # Try ISO format
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            pass
        
        return None
