"""
Wayback Machine scraper for extracting first archive date.

This module implements the WaybackScraper class that queries the Wayback
Machine API to find the first archived snapshot of a business's website.
This provides an age signal with lower confidence (weight=0.4).
"""

from datetime import datetime
from typing import Optional
import json
from urllib.parse import urlparse, quote

from src.base_scraper import BaseScraper
from src.models import Business, AgeSignal, DataSource
from src.config import Config


class WaybackScraper(BaseScraper):
    """
    Scraper for extracting first archive date from Wayback Machine.
    
    This scraper queries the Wayback Machine (Internet Archive) to find
    when a business's website was first archived, which provides a lower
    bound on when the website existed.
    
    Confidence weight: 0.4 (lower confidence)
    - Website may have existed before first archive
    - Wayback Machine doesn't archive all sites immediately
    - Provides a minimum age but not exact establishment date
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize WaybackScraper.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        super().__init__(config)
        # Wayback Machine CDX API endpoint
        self.wayback_api_url = "http://web.archive.org/cdx/search/cdx"
    
    def get_source_name(self) -> DataSource:
        """
        Get the data source name for this scraper.
        
        Returns:
            DataSource.WAYBACK
        """
        return DataSource.WAYBACK
    
    def scrape(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape first archive date from Wayback Machine.
        
        This method:
        1. Validates that the business has a website URL
        2. Queries Wayback Machine CDX API for first snapshot
        3. Returns an AgeSignal with the date and confidence weight
        
        Implements Requirement 10.1: Skip if business has no website
        
        Args:
            business: Business record with optional website URL.
        
        Returns:
            AgeSignal with first archive date if found, None otherwise.
        """
        # Skip if business has no website (Requirement 10.1)
        if not business.website:
            self.logger.debug(
                f"Skipping Wayback Machine lookup for {business.name} - no website URL"
            )
            return None
        
        try:
            # Normalize URL
            url = self._normalize_url(business.website)
            
            if not url:
                self.log_scrape_failure(
                    business=business,
                    error_type="InvalidURL",
                    details=f"Could not normalize URL: {business.website}"
                )
                return None
            
            # Query Wayback Machine API
            first_archive_date = self._query_wayback_api(url, business)
            
            if not first_archive_date:
                self.log_scrape_failure(
                    business=business,
                    error_type="NoArchiveFound",
                    details=f"No archives found for URL: {url}"
                )
                return None
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.WAYBACK
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.WAYBACK,
                date=first_archive_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'url': url,
                    'original_url': business.website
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
    
    def _normalize_url(self, url: str) -> Optional[str]:
        """
        Normalize URL for Wayback Machine query.
        
        Args:
            url: Website URL.
        
        Returns:
            Normalized URL or None if invalid.
        """
        try:
            # Add scheme if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Parse URL
            parsed = urlparse(url)
            
            # Validate
            if not parsed.netloc:
                return None
            
            # Reconstruct URL without fragment
            normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            
            # Remove trailing slash
            if normalized.endswith('/'):
                normalized = normalized[:-1]
            
            return normalized
            
        except Exception:
            return None
    
    def _query_wayback_api(self, url: str, business: Business) -> Optional[datetime]:
        """
        Query Wayback Machine CDX API for first archive date.
        
        The CDX API returns a list of all snapshots for a URL. We query
        for the first snapshot to determine when the site was first archived.
        
        API documentation: https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server
        
        Args:
            url: Normalized website URL.
            business: Business record for logging.
        
        Returns:
            First archive date if found, None otherwise.
        """
        try:
            # Build API request URL
            # Parameters:
            # - url: The URL to query
            # - output: json (return JSON format)
            # - limit: 1 (only return first snapshot)
            # - fl: timestamp (only return timestamp field)
            api_url = (
                f"{self.wayback_api_url}"
                f"?url={quote(url)}"
                f"&output=json"
                f"&limit=1"
                f"&fl=timestamp"
            )
            
            self.logger.debug(f"Querying Wayback Machine for: {url}")
            
            # Make request
            response = self.make_request(api_url)
            
            if not response:
                return None
            
            # Parse JSON response
            data = response.json()
            
            # CDX API returns array of arrays
            # First row is headers, subsequent rows are data
            if len(data) < 2:
                self.logger.debug(f"No archives found for {url}")
                return None
            
            # Extract timestamp from first data row
            timestamp_str = data[1][0]
            
            # Parse timestamp (format: YYYYMMDDhhmmss)
            archive_date = self._parse_wayback_timestamp(timestamp_str)
            
            if not archive_date:
                self.logger.warning(
                    f"Could not parse Wayback timestamp: {timestamp_str}"
                )
                return None
            
            return archive_date
            
        except json.JSONDecodeError as e:
            self.logger.debug(f"Failed to parse Wayback API response: {str(e)}")
            return None
        except Exception as e:
            self.logger.debug(f"Wayback API query failed: {str(e)}")
            return None
    
    def _parse_wayback_timestamp(self, timestamp_str: str) -> Optional[datetime]:
        """
        Parse Wayback Machine timestamp.
        
        Wayback timestamps are in format: YYYYMMDDhhmmss
        Example: 20230115103045 = 2023-01-15 10:30:45
        
        Args:
            timestamp_str: Wayback timestamp string.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        try:
            # Wayback timestamp format: YYYYMMDDhhmmss
            if len(timestamp_str) >= 8:
                # Extract date components
                year = int(timestamp_str[0:4])
                month = int(timestamp_str[4:6])
                day = int(timestamp_str[6:8])
                
                # Extract time components (if available)
                hour = 0
                minute = 0
                second = 0
                
                if len(timestamp_str) >= 10:
                    hour = int(timestamp_str[8:10])
                if len(timestamp_str) >= 12:
                    minute = int(timestamp_str[10:12])
                if len(timestamp_str) >= 14:
                    second = int(timestamp_str[12:14])
                
                # Create datetime object
                return datetime(year, month, day, hour, minute, second)
            
        except (ValueError, IndexError) as e:
            self.logger.debug(f"Failed to parse timestamp {timestamp_str}: {str(e)}")
        
        return None
    
    def get_archive_url(self, url: str, timestamp: str) -> str:
        """
        Get Wayback Machine archive URL for a specific snapshot.
        
        This is a utility method that can be used to construct the URL
        to view a specific archived snapshot.
        
        Args:
            url: Original website URL.
            timestamp: Wayback timestamp (YYYYMMDDhhmmss).
        
        Returns:
            Wayback Machine archive URL.
        """
        return f"https://web.archive.org/web/{timestamp}/{url}"
