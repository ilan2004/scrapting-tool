"""
Unit tests for ReviewScraper.

Tests the ReviewScraper class that extracts first review dates from
Google Maps pages.
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from bs4 import BeautifulSoup

from src.review_scraper import ReviewScraper
from src.models import Business, AgeSignal, DataSource
from src.config import Config


@pytest.fixture
def config():
    """Create test configuration."""
    return Config.load_default()


@pytest.fixture
def scraper(config):
    """Create ReviewScraper instance."""
    return ReviewScraper(config)


@pytest.fixture
def sample_business():
    """Create sample business with Google Maps URL."""
    return Business(
        name="Test Business",
        address="123 Test St",
        googleMapsUrl="https://www.google.com/maps/place/Test+Business"
    )


@pytest.fixture
def business_without_url():
    """Create business without Google Maps URL."""
    return Business(
        name="Test Business",
        address="123 Test St",
        googleMapsUrl=""
    )


class TestReviewScraperBasics:
    """Test basic ReviewScraper functionality."""
    
    def test_get_source_name(self, scraper):
        """Test that scraper returns correct source name."""
        assert scraper.get_source_name() == DataSource.GOOGLE_REVIEWS
    
    def test_scraper_inherits_from_base(self, scraper):
        """Test that ReviewScraper inherits from BaseScraper."""
        from src.base_scraper import BaseScraper
        assert isinstance(scraper, BaseScraper)
    
    def test_confidence_weight(self, scraper):
        """Test that scraper uses correct confidence weight (0.6)."""
        weight = scraper.config.confidenceWeights.get_weight(DataSource.GOOGLE_REVIEWS)
        assert weight == 0.6


class TestScrapeMissingURL:
    """Test scraping behavior when Google Maps URL is missing."""
    
    def test_scrape_without_url_returns_none(self, scraper, business_without_url):
        """Test that scraping without URL returns None."""
        result = scraper.scrape(business_without_url)
        assert result is None
    
    def test_scrape_without_url_logs_error(self, scraper, business_without_url):
        """Test that scraping without URL logs appropriate error."""
        with patch.object(scraper, 'log_scrape_failure') as mock_log:
            scraper.scrape(business_without_url)
            mock_log.assert_called_once()
            call_args = mock_log.call_args
            assert call_args[1]['error_type'] == 'MissingURL'


class TestScrapeRequestFailure:
    """Test scraping behavior when HTTP request fails."""
    
    def test_scrape_with_failed_request_returns_none(self, scraper, sample_business):
        """Test that failed request returns None."""
        with patch.object(scraper, 'make_request', return_value=None):
            result = scraper.scrape(sample_business)
            assert result is None
    
    def test_scrape_with_failed_request_logs_error(self, scraper, sample_business):
        """Test that failed request logs appropriate error."""
        with patch.object(scraper, 'make_request', return_value=None):
            with patch.object(scraper, 'log_scrape_failure') as mock_log:
                scraper.scrape(sample_business)
                mock_log.assert_called_once()
                call_args = mock_log.call_args
                assert call_args[1]['error_type'] == 'RequestFailed'


class TestScrapeNoReviews:
    """Test scraping behavior when no reviews are found."""
    
    def test_scrape_with_no_reviews_returns_none(self, scraper, sample_business):
        """Test that page with no reviews returns None."""
        mock_response = Mock()
        mock_response.text = "<html><body>No reviews here</body></html>"
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            assert result is None
    
    def test_scrape_with_no_reviews_logs_error(self, scraper, sample_business):
        """Test that no reviews logs appropriate error."""
        mock_response = Mock()
        mock_response.text = "<html><body>No reviews here</body></html>"
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            with patch.object(scraper, 'log_scrape_failure') as mock_log:
                scraper.scrape(sample_business)
                mock_log.assert_called_once()
                call_args = mock_log.call_args
                assert call_args[1]['error_type'] == 'NoReviewsFound'


class TestScrapeSuccessful:
    """Test successful scraping scenarios."""
    
    def test_scrape_with_relative_dates(self, scraper, sample_business):
        """Test scraping with relative date format (e.g., '2 months ago')."""
        html = """
        <html>
            <body>
                <div class="review">
                    <span>2 months ago</span>
                </div>
                <div class="review">
                    <span>5 months ago</span>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            
            assert result is not None
            assert isinstance(result, AgeSignal)
            assert result.source == DataSource.GOOGLE_REVIEWS
            assert result.confidenceWeight == 0.6
            assert isinstance(result.date, datetime)
            # Should return the earliest date (5 months ago)
            expected_date = datetime.now() - timedelta(days=5*30)
            # Allow 1 day tolerance for test execution time
            assert abs((result.date - expected_date).days) <= 1
    
    def test_scrape_with_absolute_dates(self, scraper, sample_business):
        """Test scraping with absolute date format (e.g., 'January 2023')."""
        html = """
        <html>
            <body>
                <div class="review">
                    <time datetime="2023-01-15">January 15, 2023</time>
                </div>
                <div class="review">
                    <time datetime="2023-03-20">March 20, 2023</time>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            
            assert result is not None
            assert isinstance(result, AgeSignal)
            assert result.source == DataSource.GOOGLE_REVIEWS
            assert result.confidenceWeight == 0.6
            # Should return the earliest date (January 15, 2023)
            assert result.date == datetime(2023, 1, 15)
    
    def test_scrape_with_mixed_date_formats(self, scraper, sample_business):
        """Test scraping with mixed relative and absolute dates."""
        # Use a date that's definitely older than 1 year ago
        html = """
        <html>
            <body>
                <div class="review">
                    <span>1 year ago</span>
                </div>
                <div class="review">
                    <time datetime="2022-01-01">January 1, 2022</time>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            
            assert result is not None
            assert isinstance(result, AgeSignal)
            # Should return the earliest date (January 1, 2022)
            assert result.date == datetime(2022, 1, 1)
    
    def test_scrape_logs_success(self, scraper, sample_business):
        """Test that successful scrape logs success."""
        html = """
        <html>
            <body>
                <div class="review">
                    <time datetime="2023-01-15">January 15, 2023</time>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            with patch.object(scraper, 'log_scrape_success') as mock_log:
                result = scraper.scrape(sample_business)
                mock_log.assert_called_once()
                call_args = mock_log.call_args
                assert call_args[1]['business'] == sample_business
                assert call_args[1]['signal'] == result
    
    def test_scrape_includes_metadata(self, scraper, sample_business):
        """Test that result includes metadata about reviews."""
        html = """
        <html>
            <body>
                <div class="review">
                    <time datetime="2023-01-15">January 15, 2023</time>
                </div>
                <div class="review">
                    <time datetime="2023-03-20">March 20, 2023</time>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            
            assert result is not None
            assert 'total_reviews' in result.metadata
            assert result.metadata['total_reviews'] == 2
            assert 'url' in result.metadata
            assert result.metadata['url'] == sample_business.googleMapsUrl


class TestDateParsing:
    """Test date parsing methods."""
    
    def test_parse_relative_date_days(self, scraper):
        """Test parsing 'X days ago' format."""
        date = scraper._parse_relative_date("5 days ago")
        expected = datetime.now() - timedelta(days=5)
        assert abs((date - expected).days) <= 1
    
    def test_parse_relative_date_weeks(self, scraper):
        """Test parsing 'X weeks ago' format."""
        date = scraper._parse_relative_date("3 weeks ago")
        expected = datetime.now() - timedelta(days=21)
        assert abs((date - expected).days) <= 1
    
    def test_parse_relative_date_months(self, scraper):
        """Test parsing 'X months ago' format."""
        date = scraper._parse_relative_date("6 months ago")
        expected = datetime.now() - timedelta(days=180)
        assert abs((date - expected).days) <= 1
    
    def test_parse_relative_date_years(self, scraper):
        """Test parsing 'X years ago' format."""
        date = scraper._parse_relative_date("2 years ago")
        expected = datetime.now() - timedelta(days=730)
        assert abs((date - expected).days) <= 1
    
    def test_parse_absolute_date_iso(self, scraper):
        """Test parsing ISO date format."""
        date = scraper._parse_absolute_date("2023-01-15")
        assert date == datetime(2023, 1, 15)
    
    def test_parse_absolute_date_month_year(self, scraper):
        """Test parsing 'Month Year' format."""
        date = scraper._parse_absolute_date("January 2023")
        assert date == datetime(2023, 1, 1)
    
    def test_parse_absolute_date_full(self, scraper):
        """Test parsing full date format."""
        date = scraper._parse_absolute_date("January 15, 2023")
        assert date == datetime(2023, 1, 15)
    
    def test_parse_iso_date(self, scraper):
        """Test parsing ISO format with timezone."""
        date = scraper._parse_iso_date("2023-01-15T10:30:00Z")
        assert date is not None
        assert date.year == 2023
        assert date.month == 1
        assert date.day == 15


class TestExceptionHandling:
    """Test exception handling in scraper."""
    
    def test_scrape_handles_parsing_exception(self, scraper, sample_business):
        """Test that scraper handles parsing exceptions gracefully."""
        mock_response = Mock()
        mock_response.text = "Invalid HTML <><><"
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            # Should not raise exception
            result = scraper.scrape(sample_business)
            # May return None or handle gracefully
            assert result is None or isinstance(result, AgeSignal)
    
    def test_scrape_handles_unexpected_exception(self, scraper, sample_business):
        """Test that scraper handles unexpected exceptions."""
        with patch.object(scraper, 'make_request', side_effect=Exception("Unexpected error")):
            result = scraper.scrape(sample_business)
            assert result is None


class TestEdgeCases:
    """Test edge cases."""
    
    def test_scrape_with_empty_html(self, scraper, sample_business):
        """Test scraping with empty HTML."""
        mock_response = Mock()
        mock_response.text = ""
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            assert result is None
    
    def test_scrape_with_malformed_dates(self, scraper, sample_business):
        """Test scraping with malformed date strings."""
        html = """
        <html>
            <body>
                <div class="review">
                    <span>not a date</span>
                </div>
                <div class="review">
                    <span>invalid format</span>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            assert result is None
    
    def test_scrape_with_future_dates(self, scraper, sample_business):
        """Test scraping with future dates (should still work)."""
        future_date = datetime.now() + timedelta(days=30)
        html = f"""
        <html>
            <body>
                <div class="review">
                    <time datetime="{future_date.strftime('%Y-%m-%d')}">Future date</time>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.text = html
        
        with patch.object(scraper, 'make_request', return_value=mock_response):
            result = scraper.scrape(sample_business)
            # Should still return the date even if it's in the future
            assert result is not None
            assert result.date.date() == future_date.date()
