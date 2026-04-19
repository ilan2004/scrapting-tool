"""
Citation scraper for extracting account creation dates from Yelp, Facebook, LinkedIn.

This module implements the CitationScraper class that queries multiple
citation platforms (Yelp, Facebook, LinkedIn) for business account creation
dates. This provides age signals with medium confidence (weight=0.6).
"""

from datetime import datetime
from typing import Optional, List
import re
from bs4 import BeautifulSoup

from src.base_scraper import BaseScraper
from src.models import Business, AgeSignal, DataSource
from src.config import Config


class CitationScraper(BaseScraper):
    """
    Scraper for extracting account creation dates from citation platforms.
    
    This scraper queries multiple platforms (Yelp, Facebook, LinkedIn) to find
    when a business created accounts on these services, which often correlates
    with business establishment.
    
    Confidence weight: 0.6 (medium confidence)
    - Account creation may lag behind business establishment
    - Businesses may not create accounts immediately
    - Reliable indicator but not definitive
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize CitationScraper.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        super().__init__(config)
        self.platforms = [
            ('yelp', DataSource.YELP),
            ('facebook', DataSource.FACEBOOK),
            ('linkedin', DataSource.LINKEDIN),
        ]
    
    def get_source_name(self) -> DataSource:
        """
        Get the data source name for this scraper.
        
        Note: This scraper handles multiple sources, so this returns
        a generic value. Actual signals will have specific sources.
        
        Returns:
            DataSource.YELP (as representative)
        """
        return DataSource.YELP
    
    def scrape(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape account creation dates from citation platforms.
        
        This method queries multiple platforms and returns the earliest
        account creation date found.
        
        Args:
            business: Business record.
        
        Returns:
            AgeSignal with earliest account creation date if found, None otherwise.
        """
        signals = self.scrape_all_platforms(business)
        
        if not signals:
            self.log_scrape_failure(
                business=business,
                error_type="NoAccountsFound",
                details="No accounts found on any citation platform"
            )
            return None
        
        # Return the earliest signal
        earliest_signal = min(signals, key=lambda s: s.date)
        self.log_scrape_success(business=business, signal=earliest_signal)
        
        return earliest_signal
    
    def scrape_all_platforms(self, business: Business) -> List[AgeSignal]:
        """
        Scrape all citation platforms and return all found signals.
        
        This method queries each platform independently and collects
        all available age signals.
        
        Args:
            business: Business record.
        
        Returns:
            List of AgeSignals from all platforms.
        """
        signals = []
        
        # Try Yelp
        yelp_signal = self._scrape_yelp(business)
        if yelp_signal:
            signals.append(yelp_signal)
        
        # Try Facebook
        facebook_signal = self._scrape_facebook(business)
        if facebook_signal:
            signals.append(facebook_signal)
        
        # Try LinkedIn
        linkedin_signal = self._scrape_linkedin(business)
        if linkedin_signal:
            signals.append(linkedin_signal)
        
        return signals
    
    def _scrape_yelp(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape account creation date from Yelp.
        
        Args:
            business: Business record.
        
        Returns:
            AgeSignal if found, None otherwise.
        """
        try:
            # Search for business on Yelp
            search_url = self._build_yelp_search_url(business)
            
            response = self.make_request(search_url)
            if not response:
                return None
            
            # Parse search results to find business page
            soup = BeautifulSoup(response.text, 'html.parser')
            business_url = self._extract_yelp_business_url(soup, business)
            
            if not business_url:
                self.logger.debug(f"Business not found on Yelp: {business.name}")
                return None
            
            # Fetch business page
            response = self.make_request(business_url)
            if not response:
                return None
            
            # Parse business page for account creation date
            soup = BeautifulSoup(response.text, 'html.parser')
            creation_date = self._extract_yelp_creation_date(soup)
            
            if not creation_date:
                return None
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.YELP
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.YELP,
                date=creation_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'platform': 'Yelp',
                    'url': business_url
                }
            )
            
            return signal
            
        except Exception as e:
            self.logger.debug(f"Yelp scraping failed for {business.name}: {str(e)}")
            return None
    
    def _scrape_facebook(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape account creation date from Facebook.
        
        Args:
            business: Business record.
        
        Returns:
            AgeSignal if found, None otherwise.
        """
        try:
            # Search for business on Facebook
            search_url = self._build_facebook_search_url(business)
            
            response = self.make_request(search_url)
            if not response:
                return None
            
            # Parse search results to find business page
            soup = BeautifulSoup(response.text, 'html.parser')
            business_url = self._extract_facebook_business_url(soup, business)
            
            if not business_url:
                self.logger.debug(f"Business not found on Facebook: {business.name}")
                return None
            
            # Fetch business page
            response = self.make_request(business_url)
            if not response:
                return None
            
            # Parse business page for account creation date
            soup = BeautifulSoup(response.text, 'html.parser')
            creation_date = self._extract_facebook_creation_date(soup)
            
            if not creation_date:
                return None
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.FACEBOOK
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.FACEBOOK,
                date=creation_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'platform': 'Facebook',
                    'url': business_url
                }
            )
            
            return signal
            
        except Exception as e:
            self.logger.debug(f"Facebook scraping failed for {business.name}: {str(e)}")
            return None
    
    def _scrape_linkedin(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape account creation date from LinkedIn.
        
        Args:
            business: Business record.
        
        Returns:
            AgeSignal if found, None otherwise.
        """
        try:
            # Search for business on LinkedIn
            search_url = self._build_linkedin_search_url(business)
            
            response = self.make_request(search_url)
            if not response:
                return None
            
            # Parse search results to find business page
            soup = BeautifulSoup(response.text, 'html.parser')
            business_url = self._extract_linkedin_business_url(soup, business)
            
            if not business_url:
                self.logger.debug(f"Business not found on LinkedIn: {business.name}")
                return None
            
            # Fetch business page
            response = self.make_request(business_url)
            if not response:
                return None
            
            # Parse business page for account creation date
            soup = BeautifulSoup(response.text, 'html.parser')
            creation_date = self._extract_linkedin_creation_date(soup)
            
            if not creation_date:
                return None
            
            # Get confidence weight from config
            confidence_weight = self.config.confidenceWeights.get_weight(
                DataSource.LINKEDIN
            )
            
            # Create age signal
            signal = AgeSignal(
                source=DataSource.LINKEDIN,
                date=creation_date,
                confidenceWeight=confidence_weight,
                collectedAt=datetime.now(),
                metadata={
                    'platform': 'LinkedIn',
                    'url': business_url
                }
            )
            
            return signal
            
        except Exception as e:
            self.logger.debug(f"LinkedIn scraping failed for {business.name}: {str(e)}")
            return None
    
    # URL building methods
    
    def _build_yelp_search_url(self, business: Business) -> str:
        """Build Yelp search URL for business."""
        from urllib.parse import quote
        query = f"{business.name} {business.address}"
        return f"https://www.yelp.com/search?find_desc={quote(query)}"
    
    def _build_facebook_search_url(self, business: Business) -> str:
        """Build Facebook search URL for business."""
        from urllib.parse import quote
        query = f"{business.name} {business.address}"
        return f"https://www.facebook.com/search/top?q={quote(query)}"
    
    def _build_linkedin_search_url(self, business: Business) -> str:
        """Build LinkedIn search URL for business."""
        from urllib.parse import quote
        query = business.name
        return f"https://www.linkedin.com/search/results/companies/?keywords={quote(query)}"
    
    # URL extraction methods
    
    def _extract_yelp_business_url(self, soup: BeautifulSoup, business: Business) -> Optional[str]:
        """Extract business URL from Yelp search results."""
        # Look for business links in search results
        links = soup.find_all('a', href=re.compile(r'/biz/'))
        
        for link in links:
            href = link.get('href')
            if href and '/biz/' in href:
                # Ensure it's a full URL
                if not href.startswith('http'):
                    href = 'https://www.yelp.com' + href
                return href
        
        return None
    
    def _extract_facebook_business_url(self, soup: BeautifulSoup, business: Business) -> Optional[str]:
        """Extract business URL from Facebook search results."""
        # Look for business page links
        links = soup.find_all('a', href=re.compile(r'/pages/'))
        
        for link in links:
            href = link.get('href')
            if href and '/pages/' in href:
                # Ensure it's a full URL
                if not href.startswith('http'):
                    href = 'https://www.facebook.com' + href
                return href
        
        return None
    
    def _extract_linkedin_business_url(self, soup: BeautifulSoup, business: Business) -> Optional[str]:
        """Extract business URL from LinkedIn search results."""
        # Look for company page links
        links = soup.find_all('a', href=re.compile(r'/company/'))
        
        for link in links:
            href = link.get('href')
            if href and '/company/' in href:
                # Ensure it's a full URL
                if not href.startswith('http'):
                    href = 'https://www.linkedin.com' + href
                return href
        
        return None
    
    # Date extraction methods
    
    def _extract_yelp_creation_date(self, soup: BeautifulSoup) -> Optional[datetime]:
        """
        Extract account creation date from Yelp business page.
        
        Yelp typically shows "On Yelp since [date]" or similar text.
        """
        # Look for "On Yelp since" text
        text = soup.get_text()
        
        # Pattern: "On Yelp since [date]"
        match = re.search(r'On Yelp since\s+(.+?)(?:\n|$)', text, re.IGNORECASE)
        if match:
            date_str = match.group(1).strip()
            date = self._parse_date_string(date_str)
            if date:
                return date
        
        # Look for structured data
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            try:
                import json
                data = json.loads(script.string)
                if 'datePublished' in data:
                    date = self._parse_date_string(data['datePublished'])
                    if date:
                        return date
            except:
                continue
        
        return None
    
    def _extract_facebook_creation_date(self, soup: BeautifulSoup) -> Optional[datetime]:
        """
        Extract account creation date from Facebook business page.
        
        Facebook may show "Page created - [date]" or similar text.
        """
        # Look for "Page created" text
        text = soup.get_text()
        
        # Pattern: "Page created - [date]"
        match = re.search(r'Page created[:\-\s]+(.+?)(?:\n|$)', text, re.IGNORECASE)
        if match:
            date_str = match.group(1).strip()
            date = self._parse_date_string(date_str)
            if date:
                return date
        
        # Look for structured data
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            try:
                import json
                data = json.loads(script.string)
                if 'dateCreated' in data:
                    date = self._parse_date_string(data['dateCreated'])
                    if date:
                        return date
            except:
                continue
        
        return None
    
    def _extract_linkedin_creation_date(self, soup: BeautifulSoup) -> Optional[datetime]:
        """
        Extract account creation date from LinkedIn company page.
        
        LinkedIn may show "Founded [date]" in company info.
        """
        # Look for "Founded" text
        text = soup.get_text()
        
        # Pattern: "Founded [date]"
        match = re.search(r'Founded[:\-\s]+(.+?)(?:\n|$)', text, re.IGNORECASE)
        if match:
            date_str = match.group(1).strip()
            date = self._parse_date_string(date_str)
            if date:
                return date
        
        # Look for structured data
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            try:
                import json
                data = json.loads(script.string)
                if 'foundingDate' in data:
                    date = self._parse_date_string(data['foundingDate'])
                    if date:
                        return date
            except:
                continue
        
        return None
    
    def _parse_date_string(self, date_str: str) -> Optional[datetime]:
        """
        Parse date string from citation platforms.
        
        Args:
            date_str: Date string.
        
        Returns:
            Datetime object if parsed successfully, None otherwise.
        """
        # Common date formats
        formats = [
            '%Y-%m-%d',      # 2023-01-15
            '%Y/%m/%d',      # 2023/01/15
            '%B %d, %Y',     # January 15, 2023
            '%b %d, %Y',     # Jan 15, 2023
            '%B %Y',         # January 2023
            '%b %Y',         # Jan 2023
            '%Y',            # 2023
            '%m/%d/%Y',      # 01/15/2023
            '%d/%m/%Y',      # 15/01/2023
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
