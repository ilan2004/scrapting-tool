"""
WHOIS lookup for extracting domain registration date.

This module implements the WHOISLookup class that queries WHOIS data
for domain registration dates. This provides an age signal with high
confidence (weight=0.8) about when the business website was registered.
"""

from datetime import datetime
from typing import Optional
import re
from urllib.parse import urlparse

from src.base_scraper import BaseScraper
from src.models import Business, AgeSignal, DataSource
from src.config import Config


class WHOISLookup(BaseScraper):
    """
    Scraper for extracting domain registration date via WHOIS.
    
    This scraper queries WHOIS data to find when a business's domain
    was registered, which is often close to when the business was established.
    
    Confidence weight: 0.8 (high confidence)
    - Domain registration is an official record
    - Usually happens at or near business establishment
    - Reliable indicator of business age
    - May predate actual business launch in some cases
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize WHOISLookup.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        super().__init__(config)
        # WHOIS API endpoint (using whoisxmlapi.com as example)
        # In production, this should be configurable
        self.whois_api_url = "https://www.whoisxmlapi.com/whoisserver/WhoisService"
    
    def get_source_name(self) -> DataSource:
        """
        Get the data source name for this scraper.
        
        Returns:
            DataSource.WHOIS
        """
        return DataSource.WHOIS
    
    def scrape(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape domain registration date via WHOIS lookup.
        
        This method:
        1. Validates that the business has a website URL
        2. Extracts the domain from the URL
        3. Queries WHOIS API for domain registration date
        4. Returns an AgeSignal with the date and confidence weight
        
        Implements Requirement 10.1: Skip if business has no website
        
        Args:
            business: Business record with optional website URL.
        
        Returns:
            AgeSignal with domain registration date if found, None otherwise.
        """
        # Skip if business has no website (Requirement 10.1)
        if not business.website:
            self.logger.debug(
                f"Skipping WHOIS lookup for {business.name} - no website URL"
            )
            return None
        
        try:
            # Extract domain from URL
            domain = self._extract_domain(business.website)
            
            if not domain:
                self.log_scrape_failure(
                    business=business,
                    error_type="InvalidDomain",
                    details=f"Could not extract domain from URL: {business.website}"
                )
                return None
            
            # Query WHOIS data
            registration_date = self._query_whois(domain, business)
            
            if not registration_date:
                self.log_scrape_failure(
                    business=business,
                    error_type="NoRegistrationDate",
                    details=f"Could not find registration date for domain: {domain}"
                )
                return None
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.WHOIS
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.WHOIS,
                date=registration_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'domain': domain,
                    'url': business.website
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
    
    def _extract_domain(self, url: str) -> Optional[str]:
        """
        Extract domain name from URL.
        
        Args:
            url: Website URL.
        
        Returns:
            Domain name (e.g., "example.com") or None if invalid.
        """
        try:
            # Add scheme if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Parse URL
            parsed = urlparse(url)
            domain = parsed.netloc
            
            # Remove www. prefix if present
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Validate domain format
            if not domain or '.' not in domain:
                return None
            
            return domain
            
        except Exception:
            return None
    
    def _query_whois(self, domain: str, business: Business) -> Optional[datetime]:
        """
        Query WHOIS API for domain registration date.
        
        This method tries multiple approaches:
        1. Query WHOIS API service (if available)
        2. Parse WHOIS text data for registration date
        3. Use python-whois library as fallback
        
        Args:
            domain: Domain name to query.
            business: Business record for logging.
        
        Returns:
            Registration date if found, None otherwise.
        """
        # Try using python-whois library
        try:
            import whois
            
            self.logger.debug(f"Querying WHOIS for domain: {domain}")
            
            # Query WHOIS data
            w = whois.whois(domain)
            
            # Extract creation date
            creation_date = w.creation_date
            
            if creation_date:
                # Handle list of dates (some WHOIS records return multiple dates)
                if isinstance(creation_date, list):
                    creation_date = min(creation_date)
                
                # Ensure it's a datetime object
                if isinstance(creation_date, datetime):
                    return creation_date
                
        except ImportError:
            self.logger.warning(
                "python-whois library not installed. "
                "Install with: pip install python-whois"
            )
        except Exception as e:
            self.logger.debug(f"WHOIS query failed for {domain}: {str(e)}")
        
        # Fallback: Try WHOIS API service
        registration_date = self._query_whois_api(domain, business)
        if registration_date:
            return registration_date
        
        return None
    
    def _query_whois_api(self, domain: str, business: Business) -> Optional[datetime]:
        """
        Query WHOIS API service for domain registration date.
        
        This is a fallback method that uses a WHOIS API service.
        Note: Most WHOIS APIs require an API key.
        
        Args:
            domain: Domain name to query.
            business: Business record for logging.
        
        Returns:
            Registration date if found, None otherwise.
        """
        # Note: This is a placeholder implementation
        # In production, you would need to:
        # 1. Sign up for a WHOIS API service (e.g., whoisxmlapi.com)
        # 2. Add API key to configuration
        # 3. Implement proper API request handling
        
        self.logger.debug(
            f"WHOIS API query not configured for domain: {domain}. "
            "To enable, configure WHOIS API credentials."
        )
        
        return None
    
    def _parse_whois_text(self, whois_text: str) -> Optional[datetime]:
        """
        Parse WHOIS text data to extract registration date.
        
        WHOIS data uses various field names for registration date:
        - Creation Date
        - Created Date
        - Domain Registration Date
        - Registered Date
        
        Args:
            whois_text: Raw WHOIS text data.
        
        Returns:
            Registration date if found, None otherwise.
        """
        # Common field names for registration date
        field_patterns = [
            r'Creation Date:\s*(.+)',
            r'Created Date:\s*(.+)',
            r'Domain Registration Date:\s*(.+)',
            r'Registered Date:\s*(.+)',
            r'created:\s*(.+)',
            r'registered:\s*(.+)',
        ]
        
        for pattern in field_patterns:
            match = re.search(pattern, whois_text, re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                date = self._parse_date_string(date_str)
                if date:
                    return date
        
        return None
    
    def _parse_date_string(self, date_str: str) -> Optional[datetime]:
        """
        Parse date string from WHOIS data.
        
        WHOIS dates come in various formats:
        - ISO format: "2023-01-15T10:30:00Z"
        - US format: "01/15/2023"
        - EU format: "15.01.2023"
        - Text format: "15-Jan-2023"
        
        Args:
            date_str: Date string from WHOIS data.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        # Common WHOIS date formats
        formats = [
            '%Y-%m-%dT%H:%M:%SZ',      # ISO format with time
            '%Y-%m-%d %H:%M:%S',       # ISO format with space
            '%Y-%m-%d',                # ISO format date only
            '%d-%b-%Y',                # 15-Jan-2023
            '%d.%m.%Y',                # 15.01.2023
            '%m/%d/%Y',                # 01/15/2023
            '%Y/%m/%d',                # 2023/01/15
            '%d-%m-%Y',                # 15-01-2023
            '%Y.%m.%d',                # 2023.01.15
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # Try ISO format parsing
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            pass
        
        return None
