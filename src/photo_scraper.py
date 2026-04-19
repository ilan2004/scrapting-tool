"""
Photo scraper for extracting earliest photo upload date from Google Maps.

This module implements the PhotoScraper class that extracts the earliest
photo upload date from a business's Google Maps page. This provides an age
signal with lower confidence (weight=0.4) about when the business was established.
"""

from datetime import datetime
from typing import Optional
import re
from bs4 import BeautifulSoup

from src.base_scraper import BaseScraper
from src.models import Business, AgeSignal, DataSource
from src.config import Config


class PhotoScraper(BaseScraper):
    """
    Scraper for extracting earliest photo upload date from Google Maps.
    
    This scraper analyzes a business's Google Maps page to find the earliest
    photo upload date, which serves as a proxy for when the business was established.
    
    Confidence weight: 0.4 (lower confidence)
    - Photos may not be uploaded immediately after business registration
    - First photo could be months or years after opening
    - Less reliable than reviews or official records
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize PhotoScraper.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        super().__init__(config)
    
    def get_source_name(self) -> DataSource:
        """
        Get the data source name for this scraper.
        
        Returns:
            DataSource.PHOTOS
        """
        return DataSource.PHOTOS
    
    def scrape(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape earliest photo upload date from Google Maps.
        
        This method:
        1. Validates that the business has a Google Maps URL
        2. Fetches the Google Maps page
        3. Parses the HTML to find photo upload dates
        4. Identifies the earliest photo date
        5. Returns an AgeSignal with the date and confidence weight
        
        Args:
            business: Business record with googleMapsUrl.
        
        Returns:
            AgeSignal with earliest photo date if found, None otherwise.
        """
        # Validate Google Maps URL
        if not business.googleMapsUrl:
            self.log_scrape_failure(
                business=business,
                error_type="MissingURL",
                details="Business has no Google Maps URL"
            )
            return None
        
        try:
            # Fetch Google Maps page
            response = self.make_request(business.googleMapsUrl)
            
            if not response:
                self.log_scrape_failure(
                    business=business,
                    error_type="RequestFailed",
                    details="Failed to fetch Google Maps page"
                )
                return None
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract photo dates
            photo_dates = self._extract_photo_dates(soup)
            
            if not photo_dates:
                self.log_scrape_failure(
                    business=business,
                    error_type="NoPhotosFound",
                    details="No photos found on Google Maps page"
                )
                return None
            
            # Find earliest photo date
            earliest_date = min(photo_dates)
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.PHOTOS
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.PHOTOS,
                date=earliest_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'total_photos': len(photo_dates),
                    'url': business.googleMapsUrl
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
    
    def _extract_photo_dates(self, soup: BeautifulSoup) -> list[datetime]:
        """
        Extract photo upload dates from Google Maps HTML.
        
        Google Maps displays photo dates in various formats:
        - "X days ago"
        - "X weeks ago"
        - "X months ago"
        - "X years ago"
        - Absolute dates like "January 2023"
        
        This method attempts to find and parse all photo dates.
        
        Args:
            soup: BeautifulSoup object of the Google Maps page.
        
        Returns:
            List of datetime objects representing photo upload dates.
        """
        photo_dates = []
        
        # Strategy 1: Look for photo date elements by common class patterns
        # Google Maps uses aria-label attributes for accessibility
        date_elements = soup.find_all(attrs={'aria-label': re.compile(r'.*photo.*', re.I)})
        
        for element in date_elements:
            date = self._parse_date_from_element(element)
            if date:
                photo_dates.append(date)
        
        # Strategy 2: Look for time elements (often used for dates)
        time_elements = soup.find_all('time')
        for element in time_elements:
            # Check datetime attribute
            if element.has_attr('datetime'):
                date = self._parse_iso_date(element['datetime'])
                if date:
                    photo_dates.append(date)
            # Check text content
            else:
                date = self._parse_date_from_text(element.get_text())
                if date:
                    photo_dates.append(date)
        
        # Strategy 3: Look for span/div elements with date-like text near photo elements
        photo_containers = soup.find_all(['div', 'span'], class_=re.compile(r'.*photo.*|.*image.*', re.I))
        for container in photo_containers:
            # Look for date text within or near the photo container
            text = container.get_text()
            date = self._parse_date_from_text(text)
            if date:
                photo_dates.append(date)
        
        # Strategy 4: Search for relative date patterns in all text
        all_text = soup.get_text()
        relative_dates = self._extract_relative_dates(all_text)
        photo_dates.extend(relative_dates)
        
        # Remove duplicates and sort
        unique_dates = list(set(photo_dates))
        
        return unique_dates
    
    def _parse_date_from_element(self, element) -> Optional[datetime]:
        """
        Parse date from an HTML element.
        
        Args:
            element: BeautifulSoup element.
        
        Returns:
            Datetime object if date found, None otherwise.
        """
        # Try aria-label
        if element.has_attr('aria-label'):
            date = self._parse_date_from_text(element['aria-label'])
            if date:
                return date
        
        # Try title attribute
        if element.has_attr('title'):
            date = self._parse_date_from_text(element['title'])
            if date:
                return date
        
        # Try text content
        date = self._parse_date_from_text(element.get_text())
        if date:
            return date
        
        return None
    
    def _parse_date_from_text(self, text: str) -> Optional[datetime]:
        """
        Parse date from text string.
        
        Handles various date formats:
        - Relative: "2 days ago", "3 weeks ago", "5 months ago", "1 year ago"
        - Absolute: "January 2023", "Jan 2023", "2023-01-15"
        
        Args:
            text: Text containing potential date.
        
        Returns:
            Datetime object if date found, None otherwise.
        """
        if not text:
            return None
        
        text = text.strip()
        
        # Try relative date patterns
        relative_date = self._parse_relative_date(text)
        if relative_date:
            return relative_date
        
        # Try absolute date patterns
        absolute_date = self._parse_absolute_date(text)
        if absolute_date:
            return absolute_date
        
        return None
    
    def _parse_relative_date(self, text: str) -> Optional[datetime]:
        """
        Parse relative date like "2 days ago", "3 months ago".
        
        Args:
            text: Text containing relative date.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        now = datetime.now()
        
        # Pattern: "X days/weeks/months/years ago"
        patterns = [
            (r'(\d+)\s+days?\s+ago', 1),  # days
            (r'(\d+)\s+weeks?\s+ago', 7),  # weeks
            (r'(\d+)\s+months?\s+ago', 30),  # months (approximate)
            (r'(\d+)\s+years?\s+ago', 365),  # years (approximate)
        ]
        
        for pattern, multiplier in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = int(match.group(1))
                days_ago = value * multiplier
                
                # Calculate approximate date
                from datetime import timedelta
                date = now - timedelta(days=days_ago)
                
                return date
        
        return None
    
    def _parse_absolute_date(self, text: str) -> Optional[datetime]:
        """
        Parse absolute date like "January 2023", "2023-01-15".
        
        Args:
            text: Text containing absolute date.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        # Common date formats to try
        formats = [
            '%Y-%m-%d',  # 2023-01-15
            '%Y/%m/%d',  # 2023/01/15
            '%d-%m-%Y',  # 15-01-2023
            '%d/%m/%Y',  # 15/01/2023
            '%B %Y',     # January 2023
            '%b %Y',     # Jan 2023
            '%B %d, %Y', # January 15, 2023
            '%b %d, %Y', # Jan 15, 2023
            '%Y',        # 2023
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        
        return None
    
    def _parse_iso_date(self, date_str: str) -> Optional[datetime]:
        """
        Parse ISO format date string.
        
        Args:
            date_str: ISO format date string.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        try:
            # Try parsing as ISO format
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            return None
    
    def _extract_relative_dates(self, text: str) -> list[datetime]:
        """
        Extract all relative dates from text.
        
        Args:
            text: Text to search for relative dates.
        
        Returns:
            List of datetime objects.
        """
        dates = []
        
        # Find all relative date patterns
        patterns = [
            r'(\d+)\s+days?\s+ago',
            r'(\d+)\s+weeks?\s+ago',
            r'(\d+)\s+months?\s+ago',
            r'(\d+)\s+years?\s+ago',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                date = self._parse_relative_date(match.group(0))
                if date:
                    dates.append(date)
        
        return dates
