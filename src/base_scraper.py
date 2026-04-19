"""
Base scraper class for data collection from external sources.

This module provides an abstract base class for all data source scrapers,
implementing common functionality including:
- Rate limiting (10 req/sec per source)
- Exponential backoff for HTTP 429 errors
- 30-second timeout handling
- User-Agent header management
- Error logging with timestamp, source, and details
"""

import time
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Dict, Any
import requests
from requests.exceptions import RequestException, Timeout

from src.models import Business, AgeSignal, DataSource
from src.config import Config, config as default_config
from src.logging_config import LoggerMixin


class RateLimiter:
    """
    Rate limiter to control request frequency per data source.
    
    Implements token bucket algorithm to ensure requests don't exceed
    the configured rate limit (default: 10 requests per second).
    """
    
    def __init__(self, requests_per_second: float):
        """
        Initialize rate limiter.
        
        Args:
            requests_per_second: Maximum number of requests allowed per second.
        """
        self.requests_per_second = requests_per_second
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0.0
    
    def wait_if_needed(self) -> None:
        """
        Wait if necessary to respect rate limit.
        
        This method blocks until enough time has passed since the last
        request to stay within the rate limit.
        """
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.min_interval:
            sleep_time = self.min_interval - time_since_last_request
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()


class BaseScraper(ABC, LoggerMixin):
    """
    Abstract base class for all data source scrapers.
    
    This class provides common functionality for scraping data from external
    sources, including rate limiting, exponential backoff, timeout handling,
    and error logging.
    
    Subclasses must implement the scrape() method to define source-specific
    scraping logic.
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize base scraper.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        self.config = config or default_config
        self.rate_limiter = RateLimiter(self.config.rateLimit.requestsPerSecond)
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """
        Create and configure HTTP session.
        
        Returns:
            Configured requests.Session with User-Agent header.
        """
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.userAgent.userAgent
        })
        return session
    
    @abstractmethod
    def scrape(self, business: Business) -> Optional[AgeSignal]:
        """
        Scrape age signal from data source.
        
        This method must be implemented by subclasses to define source-specific
        scraping logic.
        
        Args:
            business: Business record to scrape data for.
        
        Returns:
            AgeSignal if data was successfully collected, None otherwise.
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> DataSource:
        """
        Get the data source name for this scraper.
        
        Returns:
            DataSource enum value identifying this scraper's source.
        """
        pass
    
    def make_request(
        self,
        url: str,
        method: str = "GET",
        **kwargs
    ) -> Optional[requests.Response]:
        """
        Make HTTP request with rate limiting, timeout, and error handling.
        
        This method implements:
        - Rate limiting to respect configured requests per second
        - Exponential backoff for HTTP 429 (rate limit) errors
        - Timeout handling (30 seconds default)
        - User-Agent header injection
        - Comprehensive error logging
        
        Args:
            url: URL to request.
            method: HTTP method (GET, POST, etc.).
            **kwargs: Additional arguments to pass to requests.
        
        Returns:
            Response object if successful, None if request failed.
        """
        # Apply rate limiting
        self.rate_limiter.wait_if_needed()
        
        # Set timeout if not provided
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.config.timeout.dataSourceTimeout
        
        # Attempt request with exponential backoff
        max_retries = self.config.rateLimit.maxRetries
        base_delay = self.config.rateLimit.exponentialBackoffBase
        
        for attempt in range(max_retries):
            try:
                # Log request
                self.logger.debug(
                    f"Making {method} request to {url} "
                    f"(attempt {attempt + 1}/{max_retries})"
                )
                
                # Make request
                response = self.session.request(method, url, **kwargs)
                
                # Log response
                self._log_http_request(
                    method=method,
                    url=url,
                    status_code=response.status_code,
                    response_time=response.elapsed.total_seconds()
                )
                
                # Handle rate limiting (HTTP 429)
                if response.status_code == 429:
                    if attempt < max_retries - 1:
                        # Calculate exponential backoff delay
                        delay = base_delay * (2 ** attempt)
                        self.logger.warning(
                            f"Rate limit hit (HTTP 429) for {url}. "
                            f"Retrying in {delay} seconds..."
                        )
                        time.sleep(delay)
                        continue
                    else:
                        self.logger.error(
                            f"Rate limit hit (HTTP 429) for {url}. "
                            f"Max retries ({max_retries}) exceeded."
                        )
                        return None
                
                # Check for other HTTP errors
                response.raise_for_status()
                
                return response
                
            except Timeout:
                self._log_error(
                    error_type="Timeout",
                    url=url,
                    details=f"Request timed out after {kwargs.get('timeout')} seconds"
                )
                return None
                
            except RequestException as e:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    self.logger.warning(
                        f"Request failed for {url}: {str(e)}. "
                        f"Retrying in {delay} seconds..."
                    )
                    time.sleep(delay)
                else:
                    self._log_error(
                        error_type="RequestException",
                        url=url,
                        details=str(e)
                    )
                    return None
            
            except Exception as e:
                self._log_error(
                    error_type=type(e).__name__,
                    url=url,
                    details=str(e)
                )
                return None
        
        return None
    
    def _log_http_request(
        self,
        method: str,
        url: str,
        status_code: int,
        response_time: float
    ) -> None:
        """
        Log HTTP request details.
        
        Args:
            method: HTTP method used.
            url: URL requested.
            status_code: HTTP status code received.
            response_time: Response time in seconds.
        """
        self.logger.info(
            f"HTTP {method} {url} - Status: {status_code} - "
            f"Time: {response_time:.3f}s"
        )
    
    def _log_error(
        self,
        error_type: str,
        url: str,
        details: str,
        business_id: Optional[str] = None
    ) -> None:
        """
        Log error with timestamp, source, and details.
        
        Implements requirement 14.1: Error logging with timestamp, source,
        and details.
        
        Args:
            error_type: Type of error that occurred.
            url: URL that was being accessed.
            details: Detailed error message.
            business_id: Optional business identifier.
        """
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'source': self.get_source_name().value,
            'error_type': error_type,
            'url': url,
            'details': details
        }
        
        if business_id:
            error_info['business_id'] = business_id
        
        self.logger.error(
            f"Data source error - "
            f"Source: {error_info['source']}, "
            f"Type: {error_info['error_type']}, "
            f"URL: {error_info['url']}, "
            f"Details: {error_info['details']}"
            + (f", Business ID: {business_id}" if business_id else "")
        )
    
    def log_scrape_failure(
        self,
        business: Business,
        error_type: str,
        details: str
    ) -> None:
        """
        Log scraping failure for a specific business.
        
        Args:
            business: Business record that failed to scrape.
            error_type: Type of error that occurred.
            details: Detailed error message.
        """
        self.logger.error(
            f"Scraping failed - "
            f"Source: {self.get_source_name().value}, "
            f"Business: {business.name} (ID: {business.id}), "
            f"Error: {error_type}, "
            f"Details: {details}"
        )
    
    def log_scrape_success(
        self,
        business: Business,
        signal: AgeSignal
    ) -> None:
        """
        Log successful scraping operation.
        
        Args:
            business: Business record that was scraped.
            signal: Age signal that was collected.
        """
        self.logger.info(
            f"Scraping successful - "
            f"Source: {self.get_source_name().value}, "
            f"Business: {business.name} (ID: {business.id}), "
            f"Date: {signal.date.isoformat()}, "
            f"Weight: {signal.confidenceWeight}"
        )
    
    def __del__(self):
        """Clean up resources."""
        if hasattr(self, 'session'):
            self.session.close()
