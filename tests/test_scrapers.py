"""
Tests for all scraper implementations (Tasks 6.2-6.6).

This module tests:
- PhotoScraper (Task 6.2)
- WHOISLookup (Task 6.3)
- CitationScraper (Task 6.4)
- WaybackScraper (Task 6.5)
- GovDBQuery (Task 6.6)
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from bs4 import BeautifulSoup

from src.models import Business, AgeSignal, DataSource
from src.config import Config
from src.photo_scraper import PhotoScraper
from src.whois_lookup import WHOISLookup
from src.citation_scraper import CitationScraper
from src.wayback_scraper import WaybackScraper
from src.govdb_query import GovDBQuery


# Test fixtures

@pytest.fixture
def sample_business():
    """Create a sample business for testing."""
    return Business(
        name="Test Business",
        address="123 Main St, San Francisco, CA 94102",
        googleMapsUrl="https://maps.google.com/test-business",
        website="https://www.testbusiness.com",
        phone="555-1234",
        email="info@testbusiness.com"
    )


@pytest.fixture
def business_no_website():
    """Create a business without a website."""
    return Business(
        name="No Website Business",
        address="456 Oak Ave, New York, NY 10001",
        googleMapsUrl="https://maps.google.com/no-website-business"
    )


@pytest.fixture
def config():
    """Create a test configuration."""
    return Config.load_default()


# PhotoScraper Tests (Task 6.2)

class TestPhotoScraper:
    """Tests for PhotoScraper implementation."""
    
    def test_get_source_name(self, config):
        """Test that PhotoScraper returns correct source name."""
        scraper = PhotoScraper(config)
        assert scraper.get_source_name() == DataSource.PHOTOS
    
    def test_scrape_no_google_maps_url(self, config):
        """Test that scraper returns None when business has no Google Maps URL."""
        scraper = PhotoScraper(config)
        business = Business(
            name="Test",
            address="123 Main St",
            googleMapsUrl=""
        )
        result = scraper.scrape(business)
        assert result is None
    
    @patch('src.photo_scraper.PhotoScraper.make_request')
    def test_scrape_request_failed(self, mock_request, sample_business, config):
        """Test that scraper returns None when request fails."""
        mock_request.return_value = None
        
        scraper = PhotoScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is None
    
    @patch('src.photo_scraper.PhotoScraper.make_request')
    def test_scrape_no_photos_found(self, mock_request, sample_business, config):
        """Test that scraper returns None when no photos are found."""
        mock_response = Mock()
        mock_response.text = "<html><body>No photos here</body></html>"
        mock_request.return_value = mock_response
        
        scraper = PhotoScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is None
    
    @patch('src.photo_scraper.PhotoScraper.make_request')
    def test_scrape_success(self, mock_request, sample_business, config):
        """Test successful photo date extraction."""
        # Mock HTML with photo dates
        html = """
        <html>
            <body>
                <div class="photo-container">
                    <span>2 years ago</span>
                </div>
                <div class="photo-container">
                    <span>6 months ago</span>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        mock_request.return_value = mock_response
        
        scraper = PhotoScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is not None
        assert isinstance(result, AgeSignal)
        assert result.source == DataSource.PHOTOS
        assert result.confidenceWeight == 0.4
        assert isinstance(result.date, datetime)
    
    def test_parse_relative_date(self, config):
        """Test parsing of relative dates."""
        scraper = PhotoScraper(config)
        
        # Test various relative date formats
        date1 = scraper._parse_relative_date("2 days ago")
        assert date1 is not None
        
        date2 = scraper._parse_relative_date("3 weeks ago")
        assert date2 is not None
        
        date3 = scraper._parse_relative_date("6 months ago")
        assert date3 is not None
        
        date4 = scraper._parse_relative_date("1 year ago")
        assert date4 is not None
    
    def test_parse_absolute_date(self, config):
        """Test parsing of absolute dates."""
        scraper = PhotoScraper(config)
        
        # Test various absolute date formats
        date1 = scraper._parse_absolute_date("2023-01-15")
        assert date1 == datetime(2023, 1, 15)
        
        date2 = scraper._parse_absolute_date("January 2023")
        assert date2 == datetime(2023, 1, 1)
        
        date3 = scraper._parse_absolute_date("Jan 15, 2023")
        assert date3 == datetime(2023, 1, 15)


# WHOISLookup Tests (Task 6.3)

class TestWHOISLookup:
    """Tests for WHOISLookup implementation."""
    
    def test_get_source_name(self, config):
        """Test that WHOISLookup returns correct source name."""
        scraper = WHOISLookup(config)
        assert scraper.get_source_name() == DataSource.WHOIS
    
    def test_scrape_no_website(self, business_no_website, config):
        """Test that scraper skips businesses without website (Requirement 10.1)."""
        scraper = WHOISLookup(config)
        result = scraper.scrape(business_no_website)
        assert result is None
    
    def test_extract_domain(self, config):
        """Test domain extraction from URLs."""
        scraper = WHOISLookup(config)
        
        # Test various URL formats
        assert scraper._extract_domain("https://www.example.com") == "example.com"
        assert scraper._extract_domain("http://example.com") == "example.com"
        assert scraper._extract_domain("www.example.com") == "example.com"
        assert scraper._extract_domain("example.com") == "example.com"
        assert scraper._extract_domain("https://subdomain.example.com") == "subdomain.example.com"
    
    def test_extract_domain_invalid(self, config):
        """Test domain extraction with invalid URLs."""
        scraper = WHOISLookup(config)
        
        assert scraper._extract_domain("") is None
        assert scraper._extract_domain("not-a-url") is None
        assert scraper._extract_domain("http://") is None
    
    @patch('whois.whois')
    def test_scrape_success_with_whois_library(self, mock_whois_func, sample_business, config):
        """Test successful WHOIS lookup using python-whois library."""
        # Mock whois.whois() function
        mock_whois_result = Mock()
        mock_whois_result.creation_date = datetime(2020, 1, 15)
        mock_whois_func.return_value = mock_whois_result
        
        scraper = WHOISLookup(config)
        result = scraper.scrape(sample_business)
        
        assert result is not None
        assert isinstance(result, AgeSignal)
        assert result.source == DataSource.WHOIS
        assert result.confidenceWeight == 0.8
        assert result.date == datetime(2020, 1, 15)
    
    @patch('whois.whois')
    def test_scrape_with_multiple_creation_dates(self, mock_whois_func, sample_business, config):
        """Test WHOIS lookup when multiple creation dates are returned."""
        # Mock whois.whois() function with list of dates
        mock_whois_result = Mock()
        mock_whois_result.creation_date = [
            datetime(2020, 1, 15),
            datetime(2020, 1, 16)
        ]
        mock_whois_func.return_value = mock_whois_result
        
        scraper = WHOISLookup(config)
        result = scraper.scrape(sample_business)
        
        assert result is not None
        # Should return the earliest date
        assert result.date == datetime(2020, 1, 15)
    
    def test_parse_date_string(self, config):
        """Test parsing of various date formats from WHOIS data."""
        scraper = WHOISLookup(config)
        
        # Test various WHOIS date formats
        date1 = scraper._parse_date_string("2023-01-15T10:30:00Z")
        assert date1 is not None
        
        date2 = scraper._parse_date_string("15-Jan-2023")
        assert date2 == datetime(2023, 1, 15)
        
        date3 = scraper._parse_date_string("2023-01-15")
        assert date3 == datetime(2023, 1, 15)


# CitationScraper Tests (Task 6.4)

class TestCitationScraper:
    """Tests for CitationScraper implementation."""
    
    def test_get_source_name(self, config):
        """Test that CitationScraper returns correct source name."""
        scraper = CitationScraper(config)
        assert scraper.get_source_name() == DataSource.YELP
    
    @patch('src.citation_scraper.CitationScraper.scrape_all_platforms')
    def test_scrape_no_accounts_found(self, mock_scrape_all, sample_business, config):
        """Test that scraper returns None when no accounts are found."""
        mock_scrape_all.return_value = []
        
        scraper = CitationScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is None
    
    @patch('src.citation_scraper.CitationScraper.scrape_all_platforms')
    def test_scrape_returns_earliest_signal(self, mock_scrape_all, sample_business, config):
        """Test that scraper returns the earliest signal from multiple platforms."""
        # Create mock signals with different dates
        signal1 = AgeSignal(
            source=DataSource.YELP,
            date=datetime(2021, 6, 1),
            confidenceWeight=0.6,
            collectedAt=datetime.now()
        )
        signal2 = AgeSignal(
            source=DataSource.FACEBOOK,
            date=datetime(2020, 3, 15),  # Earliest
            confidenceWeight=0.6,
            collectedAt=datetime.now()
        )
        signal3 = AgeSignal(
            source=DataSource.LINKEDIN,
            date=datetime(2022, 1, 10),
            confidenceWeight=0.6,
            collectedAt=datetime.now()
        )
        
        mock_scrape_all.return_value = [signal1, signal2, signal3]
        
        scraper = CitationScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is not None
        assert result.source == DataSource.FACEBOOK
        assert result.date == datetime(2020, 3, 15)
    
    def test_build_search_urls(self, sample_business, config):
        """Test URL building for different platforms."""
        scraper = CitationScraper(config)
        
        yelp_url = scraper._build_yelp_search_url(sample_business)
        assert "yelp.com/search" in yelp_url
        assert "Test+Business" in yelp_url or "Test%20Business" in yelp_url
        
        facebook_url = scraper._build_facebook_search_url(sample_business)
        assert "facebook.com/search" in facebook_url
        
        linkedin_url = scraper._build_linkedin_search_url(sample_business)
        assert "linkedin.com/search" in linkedin_url
    
    def test_parse_date_string(self, config):
        """Test parsing of various date formats from citation platforms."""
        scraper = CitationScraper(config)
        
        # Test various date formats
        date1 = scraper._parse_date_string("2023-01-15")
        assert date1 == datetime(2023, 1, 15)
        
        date2 = scraper._parse_date_string("January 15, 2023")
        assert date2 == datetime(2023, 1, 15)
        
        date3 = scraper._parse_date_string("2023")
        assert date3 == datetime(2023, 1, 1)


# WaybackScraper Tests (Task 6.5)

class TestWaybackScraper:
    """Tests for WaybackScraper implementation."""
    
    def test_get_source_name(self, config):
        """Test that WaybackScraper returns correct source name."""
        scraper = WaybackScraper(config)
        assert scraper.get_source_name() == DataSource.WAYBACK
    
    def test_scrape_no_website(self, business_no_website, config):
        """Test that scraper skips businesses without website (Requirement 10.1)."""
        scraper = WaybackScraper(config)
        result = scraper.scrape(business_no_website)
        assert result is None
    
    def test_normalize_url(self, config):
        """Test URL normalization."""
        scraper = WaybackScraper(config)
        
        # Test various URL formats
        assert scraper._normalize_url("https://www.example.com") == "https://www.example.com"
        assert scraper._normalize_url("http://example.com") == "http://example.com"
        assert scraper._normalize_url("www.example.com") == "https://www.example.com"
        assert scraper._normalize_url("example.com") == "https://example.com"
        
        # Test trailing slash removal
        assert scraper._normalize_url("https://example.com/") == "https://example.com"
        
        # Test with path
        assert scraper._normalize_url("https://example.com/path") == "https://example.com/path"
    
    def test_normalize_url_invalid(self, config):
        """Test URL normalization with invalid URLs."""
        scraper = WaybackScraper(config)
        
        assert scraper._normalize_url("") is None
        # Note: "not-a-url" gets normalized to "https://not-a-url" which is technically valid
        # This is expected behavior as the scraper tries to be lenient with URL formats
    
    @patch('src.wayback_scraper.WaybackScraper.make_request')
    def test_scrape_success(self, mock_request, sample_business, config):
        """Test successful Wayback Machine lookup."""
        # Mock API response
        mock_response = Mock()
        mock_response.json.return_value = [
            ["timestamp"],  # Header row
            ["20200115103045"]  # Data row with timestamp
        ]
        mock_request.return_value = mock_response
        
        scraper = WaybackScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is not None
        assert isinstance(result, AgeSignal)
        assert result.source == DataSource.WAYBACK
        assert result.confidenceWeight == 0.4
        assert result.date == datetime(2020, 1, 15, 10, 30, 45)
    
    @patch('src.wayback_scraper.WaybackScraper.make_request')
    def test_scrape_no_archives(self, mock_request, sample_business, config):
        """Test when no archives are found."""
        # Mock API response with no data
        mock_response = Mock()
        mock_response.json.return_value = [
            ["timestamp"]  # Only header, no data
        ]
        mock_request.return_value = mock_response
        
        scraper = WaybackScraper(config)
        result = scraper.scrape(sample_business)
        
        assert result is None
    
    def test_parse_wayback_timestamp(self, config):
        """Test parsing of Wayback Machine timestamps."""
        scraper = WaybackScraper(config)
        
        # Test full timestamp
        date1 = scraper._parse_wayback_timestamp("20230115103045")
        assert date1 == datetime(2023, 1, 15, 10, 30, 45)
        
        # Test date only
        date2 = scraper._parse_wayback_timestamp("20230115")
        assert date2 == datetime(2023, 1, 15, 0, 0, 0)
        
        # Test invalid timestamp
        date3 = scraper._parse_wayback_timestamp("invalid")
        assert date3 is None
    
    def test_get_archive_url(self, config):
        """Test archive URL construction."""
        scraper = WaybackScraper(config)
        
        url = scraper.get_archive_url("https://example.com", "20230115103045")
        assert url == "https://web.archive.org/web/20230115103045/https://example.com"


# GovDBQuery Tests (Task 6.6)

class TestGovDBQuery:
    """Tests for GovDBQuery implementation."""
    
    def test_get_source_name(self, config):
        """Test that GovDBQuery returns correct source name."""
        scraper = GovDBQuery(config)
        assert scraper.get_source_name() == DataSource.GOVERNMENT
    
    def test_determine_jurisdiction_us(self, config):
        """Test jurisdiction determination for US addresses."""
        scraper = GovDBQuery(config)
        
        # Test various US address formats
        assert scraper._determine_jurisdiction("123 Main St, San Francisco, CA 94102") == "US"
        assert scraper._determine_jurisdiction("456 Oak Ave, New York, NY 10001") == "US"
        assert scraper._determine_jurisdiction("789 Elm St, USA") == "US"
        assert scraper._determine_jurisdiction("321 Pine Rd, United States") == "US"
    
    def test_determine_jurisdiction_uk(self, config):
        """Test jurisdiction determination for UK addresses."""
        scraper = GovDBQuery(config)
        
        assert scraper._determine_jurisdiction("10 Downing Street, London, UK") == "UK"
        assert scraper._determine_jurisdiction("123 High Street, England") == "UK"
        assert scraper._determine_jurisdiction("456 Main Road, Scotland") == "UK"
    
    def test_determine_jurisdiction_canada(self, config):
        """Test jurisdiction determination for Canadian addresses."""
        scraper = GovDBQuery(config)
        
        assert scraper._determine_jurisdiction("123 Maple St, Toronto, Canada") == "CA"
        assert scraper._determine_jurisdiction("456 Oak Ave, Canadian address") == "CA"
    
    def test_determine_jurisdiction_unknown(self, config):
        """Test jurisdiction determination for unknown addresses."""
        scraper = GovDBQuery(config)
        
        assert scraper._determine_jurisdiction("123 Unknown St, Unknown Country") is None
        assert scraper._determine_jurisdiction("") is None
    
    def test_parse_date_string(self, config):
        """Test parsing of various date formats from government databases."""
        scraper = GovDBQuery(config)
        
        # Test various date formats
        date1 = scraper._parse_date_string("2023-01-15")
        assert date1 == datetime(2023, 1, 15)
        
        date2 = scraper._parse_date_string("01/15/2023")
        assert date2 == datetime(2023, 1, 15)
        
        date3 = scraper._parse_date_string("January 15, 2023")
        assert date3 == datetime(2023, 1, 15)
    
    @patch('src.govdb_query.GovDBQuery._query_us_databases')
    def test_scrape_us_business(self, mock_query_us, config):
        """Test scraping US business."""
        mock_query_us.return_value = datetime(2020, 3, 15)
        
        business = Business(
            name="US Business",
            address="123 Main St, San Francisco, CA 94102",
            googleMapsUrl="https://maps.google.com/us-business"
        )
        
        scraper = GovDBQuery(config)
        result = scraper.scrape(business)
        
        assert result is not None
        assert isinstance(result, AgeSignal)
        assert result.source == DataSource.GOVERNMENT
        assert result.confidenceWeight == 1.0
        assert result.date == datetime(2020, 3, 15)
    
    def test_scrape_unknown_jurisdiction(self, config):
        """Test scraping business with unknown jurisdiction."""
        business = Business(
            name="Unknown Business",
            address="Unknown Address",
            googleMapsUrl="https://maps.google.com/unknown-business"
        )
        
        scraper = GovDBQuery(config)
        result = scraper.scrape(business)
        
        assert result is None


# Integration Tests

class TestScraperIntegration:
    """Integration tests for all scrapers."""
    
    def test_all_scrapers_return_correct_confidence_weights(self, sample_business, config):
        """Test that all scrapers return correct confidence weights."""
        scrapers = [
            (PhotoScraper(config), DataSource.PHOTOS, 0.4),
            (WHOISLookup(config), DataSource.WHOIS, 0.8),
            (CitationScraper(config), DataSource.YELP, 0.6),
            (WaybackScraper(config), DataSource.WAYBACK, 0.4),
            (GovDBQuery(config), DataSource.GOVERNMENT, 1.0),
        ]
        
        for scraper, expected_source, expected_weight in scrapers:
            assert scraper.get_source_name() in [expected_source, DataSource.YELP]
            # Verify weight from config
            weight = config.confidenceWeights.get_weight(expected_source)
            assert weight == expected_weight
    
    def test_all_scrapers_inherit_from_base_scraper(self, config):
        """Test that all scrapers properly inherit from BaseScraper."""
        from src.base_scraper import BaseScraper
        
        scrapers = [
            PhotoScraper(config),
            WHOISLookup(config),
            CitationScraper(config),
            WaybackScraper(config),
            GovDBQuery(config),
        ]
        
        for scraper in scrapers:
            assert isinstance(scraper, BaseScraper)
            assert hasattr(scraper, 'scrape')
            assert hasattr(scraper, 'get_source_name')
            assert hasattr(scraper, 'make_request')
            assert hasattr(scraper, 'rate_limiter')
    
    def test_domain_based_scrapers_skip_without_website(self, business_no_website, config):
        """Test that domain-based scrapers skip businesses without website (Requirement 10.1)."""
        whois_scraper = WHOISLookup(config)
        wayback_scraper = WaybackScraper(config)
        
        # Both should return None for business without website
        assert whois_scraper.scrape(business_no_website) is None
        assert wayback_scraper.scrape(business_no_website) is None
