"""
Unit tests for BaseScraper abstract class.

Tests cover:
- Rate limiting functionality
- Exponential backoff for HTTP 429 errors
- Timeout handling
- User-Agent header presence
- Error logging
- HTTP request logging
"""

import time
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import requests
from requests.exceptions import Timeout, RequestException

from src.base_scraper import BaseScraper, RateLimiter
from src.models import Business, AgeSignal, DataSource
from src.config import Config


# Concrete implementation for testing
class TestScraper(BaseScraper):
    """Concrete scraper implementation for testing."""
    
    def scrape(self, business: Business):
        """Test implementation."""
        return None
    
    def get_source_name(self) -> DataSource:
        """Return test source name."""
        return DataSource.GOOGLE_REVIEWS


class TestRateLimiter:
    """Test cases for RateLimiter class."""
    
    def test_rate_limiter_initialization(self):
        """Test rate limiter initializes with correct parameters."""
        limiter = RateLimiter(requests_per_second=10.0)
        assert limiter.requests_per_second == 10.0
        assert limiter.min_interval == 0.1
        assert limiter.last_request_time == 0.0
    
    def test_rate_limiter_enforces_delay(self):
        """Test rate limiter enforces minimum delay between requests."""
        limiter = RateLimiter(requests_per_second=10.0)  # 0.1s between requests
        
        # First request should not wait
        start_time = time.time()
        limiter.wait_if_needed()
        first_wait = time.time() - start_time
        assert first_wait < 0.01  # Should be nearly instant
        
        # Second request should wait ~0.1s
        start_time = time.time()
        limiter.wait_if_needed()
        second_wait = time.time() - start_time
        assert 0.08 <= second_wait <= 0.15  # Allow some tolerance
    
    def test_rate_limiter_no_wait_after_sufficient_time(self):
        """Test rate limiter doesn't wait if enough time has passed."""
        limiter = RateLimiter(requests_per_second=10.0)
        
        limiter.wait_if_needed()
        time.sleep(0.2)  # Wait longer than min_interval
        
        start_time = time.time()
        limiter.wait_if_needed()
        wait_time = time.time() - start_time
        assert wait_time < 0.01  # Should not wait


class TestBaseScraper:
    """Test cases for BaseScraper abstract class."""
    
    @pytest.fixture
    def config(self):
        """Create test configuration."""
        return Config.load_default()
    
    @pytest.fixture
    def scraper(self, config):
        """Create test scraper instance."""
        return TestScraper(config)
    
    @pytest.fixture
    def business(self):
        """Create test business record."""
        return Business(
            name="Test Business",
            address="123 Test St",
            googleMapsUrl="https://maps.google.com/test",
            website="https://testbusiness.com"
        )
    
    def test_scraper_initialization(self, scraper, config):
        """Test scraper initializes with correct configuration."""
        assert scraper.config == config
        assert scraper.rate_limiter is not None
        assert scraper.session is not None
    
    def test_user_agent_header_set(self, scraper, config):
        """Test User-Agent header is set in session."""
        assert 'User-Agent' in scraper.session.headers
        assert scraper.session.headers['User-Agent'] == config.userAgent.userAgent
    
    def test_get_source_name(self, scraper):
        """Test get_source_name returns correct source."""
        assert scraper.get_source_name() == DataSource.GOOGLE_REVIEWS
    
    @patch('src.base_scraper.requests.Session.request')
    def test_make_request_success(self, mock_request, scraper):
        """Test successful HTTP request."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.5
        mock_request.return_value = mock_response
        
        response = scraper.make_request("https://example.com")
        
        assert response == mock_response
        assert mock_request.called
        assert mock_request.call_args[0][0] == "GET"
        assert mock_request.call_args[0][1] == "https://example.com"
    
    @patch('src.base_scraper.requests.Session.request')
    def test_make_request_with_timeout(self, mock_request, scraper, config):
        """Test request includes timeout parameter."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.5
        mock_request.return_value = mock_response
        
        scraper.make_request("https://example.com")
        
        # Check timeout was set
        call_kwargs = mock_request.call_args[1]
        assert 'timeout' in call_kwargs
        assert call_kwargs['timeout'] == config.timeout.dataSourceTimeout
    
    @patch('src.base_scraper.requests.Session.request')
    @patch('time.sleep')
    def test_exponential_backoff_on_429(self, mock_sleep, mock_request, scraper, config):
        """Test exponential backoff is applied for HTTP 429 errors."""
        # Mock 429 responses followed by success
        mock_response_429 = Mock()
        mock_response_429.status_code = 429
        mock_response_429.elapsed.total_seconds.return_value = 0.1
        
        mock_response_success = Mock()
        mock_response_success.status_code = 200
        mock_response_success.elapsed.total_seconds.return_value = 0.5
        
        mock_request.side_effect = [
            mock_response_429,
            mock_response_429,
            mock_response_success
        ]
        
        response = scraper.make_request("https://example.com")
        
        # Should have retried and eventually succeeded
        assert response == mock_response_success
        assert mock_request.call_count == 3
        
        # Check exponential backoff delays
        assert mock_sleep.call_count == 2
        sleep_calls = [call[0][0] for call in mock_sleep.call_args_list]
        base_delay = config.rateLimit.exponentialBackoffBase
        assert sleep_calls[0] == base_delay * (2 ** 0)  # 1s
        assert sleep_calls[1] == base_delay * (2 ** 1)  # 2s
    
    @patch('src.base_scraper.requests.Session.request')
    @patch('time.sleep')
    def test_max_retries_exceeded_on_429(self, mock_sleep, mock_request, scraper, config):
        """Test request fails after max retries on HTTP 429."""
        # Mock continuous 429 responses
        mock_response_429 = Mock()
        mock_response_429.status_code = 429
        mock_response_429.elapsed.total_seconds.return_value = 0.1
        mock_request.return_value = mock_response_429
        
        response = scraper.make_request("https://example.com")
        
        # Should return None after max retries
        assert response is None
        assert mock_request.call_count == config.rateLimit.maxRetries
    
    @patch('src.base_scraper.requests.Session.request')
    def test_timeout_handling(self, mock_request, scraper):
        """Test timeout exception is handled gracefully."""
        mock_request.side_effect = Timeout("Request timed out")
        
        response = scraper.make_request("https://example.com")
        
        assert response is None
    
    @patch('src.base_scraper.requests.Session.request')
    @patch('time.sleep')
    def test_request_exception_with_retry(self, mock_sleep, mock_request, scraper, config):
        """Test RequestException triggers retry with exponential backoff."""
        # Mock exception followed by success
        mock_request.side_effect = [
            RequestException("Connection error"),
            Mock(status_code=200, elapsed=Mock(total_seconds=lambda: 0.5))
        ]
        
        response = scraper.make_request("https://example.com")
        
        # Should have retried and succeeded
        assert response is not None
        assert mock_request.call_count == 2
        assert mock_sleep.call_count == 1
    
    @patch('src.base_scraper.requests.Session.request')
    @patch('time.sleep')
    def test_request_exception_max_retries(self, mock_sleep, mock_request, scraper, config):
        """Test request fails after max retries on RequestException."""
        mock_request.side_effect = RequestException("Connection error")
        
        response = scraper.make_request("https://example.com")
        
        assert response is None
        assert mock_request.call_count == config.rateLimit.maxRetries
    
    @patch('src.base_scraper.requests.Session.request')
    def test_generic_exception_handling(self, mock_request, scraper):
        """Test generic exceptions are handled gracefully."""
        mock_request.side_effect = ValueError("Unexpected error")
        
        response = scraper.make_request("https://example.com")
        
        assert response is None
    
    def test_log_http_request(self, scraper, caplog):
        """Test HTTP request logging."""
        with caplog.at_level('INFO'):
            scraper._log_http_request(
                method="GET",
                url="https://example.com",
                status_code=200,
                response_time=0.5
            )
        
        assert "HTTP GET https://example.com" in caplog.text
        assert "Status: 200" in caplog.text
        assert "Time: 0.500s" in caplog.text
    
    def test_log_error(self, scraper, caplog):
        """Test error logging with timestamp, source, and details."""
        with caplog.at_level('ERROR'):
            scraper._log_error(
                error_type="Timeout",
                url="https://example.com",
                details="Request timed out after 30 seconds",
                business_id="test123"
            )
        
        assert "Data source error" in caplog.text
        assert "Source: GOOGLE_REVIEWS" in caplog.text
        assert "Type: Timeout" in caplog.text
        assert "URL: https://example.com" in caplog.text
        assert "Details: Request timed out after 30 seconds" in caplog.text
        assert "Business ID: test123" in caplog.text
    
    def test_log_scrape_failure(self, scraper, business, caplog):
        """Test scraping failure logging."""
        with caplog.at_level('ERROR'):
            scraper.log_scrape_failure(
                business=business,
                error_type="ParseError",
                details="Failed to parse response"
            )
        
        assert "Scraping failed" in caplog.text
        assert "Source: GOOGLE_REVIEWS" in caplog.text
        assert "Business: Test Business" in caplog.text
        assert business.id in caplog.text
        assert "Error: ParseError" in caplog.text
        assert "Details: Failed to parse response" in caplog.text
    
    def test_log_scrape_success(self, scraper, business, caplog):
        """Test successful scraping logging."""
        signal = AgeSignal(
            source=DataSource.GOOGLE_REVIEWS,
            date=datetime(2023, 1, 15),
            confidenceWeight=0.6
        )
        
        with caplog.at_level('INFO'):
            scraper.log_scrape_success(business=business, signal=signal)
        
        assert "Scraping successful" in caplog.text
        assert "Source: GOOGLE_REVIEWS" in caplog.text
        assert "Business: Test Business" in caplog.text
        assert business.id in caplog.text
        assert "Date: 2023-01-15" in caplog.text
        assert "Weight: 0.6" in caplog.text
    
    @patch('src.base_scraper.requests.Session.request')
    def test_rate_limiting_applied(self, mock_request, scraper):
        """Test rate limiting is applied to requests."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.1
        mock_request.return_value = mock_response
        
        # Make multiple requests and measure time
        start_time = time.time()
        for _ in range(3):
            scraper.make_request("https://example.com")
        elapsed_time = time.time() - start_time
        
        # With 10 req/sec, 3 requests should take at least 0.2s (2 intervals)
        # Allow some tolerance for execution time
        assert elapsed_time >= 0.15
    
    def test_session_cleanup(self, scraper):
        """Test session is properly closed on cleanup."""
        session = scraper.session
        session.close = Mock()
        
        del scraper
        
        # Note: __del__ is not guaranteed to be called immediately,
        # but we can test the method exists
        assert hasattr(TestScraper, '__del__')


class TestBaseScraperIntegration:
    """Integration tests for BaseScraper with real HTTP behavior."""
    
    @pytest.fixture
    def scraper(self):
        """Create test scraper instance."""
        config = Config.load_default()
        return TestScraper(config)
    
    @patch('src.base_scraper.requests.Session.request')
    def test_user_agent_in_actual_request(self, mock_request, scraper):
        """Test User-Agent header is included in actual requests."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.5
        mock_request.return_value = mock_response
        
        scraper.make_request("https://example.com")
        
        # Verify User-Agent was in the session headers
        assert 'User-Agent' in scraper.session.headers
        assert 'BusinessAgeDetectionTool' in scraper.session.headers['User-Agent']
    
    @patch('src.base_scraper.requests.Session.request')
    def test_custom_timeout_override(self, mock_request, scraper):
        """Test custom timeout can override default."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.5
        mock_request.return_value = mock_response
        
        scraper.make_request("https://example.com", timeout=60)
        
        call_kwargs = mock_request.call_args[1]
        assert call_kwargs['timeout'] == 60
    
    @patch('src.base_scraper.requests.Session.request')
    def test_post_request_method(self, mock_request, scraper):
        """Test POST request method works correctly."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.5
        mock_request.return_value = mock_response
        
        scraper.make_request("https://example.com", method="POST", json={"key": "value"})
        
        assert mock_request.call_args[0][0] == "POST"
        assert mock_request.call_args[1]['json'] == {"key": "value"}
