"""
Unit tests for configuration.

Tests the configuration system to ensure all settings are properly
initialized and accessible.
"""

import pytest
from src.config import (
    Config,
    RateLimitConfig,
    TimeoutConfig,
    CacheConfig,
    ConfidenceWeights,
    ScoringConfig,
    PriorityConfig,
    BatchProcessingConfig,
    LoggingConfig,
    UserAgentConfig,
)
from src.models import DataSource


class TestConfidenceWeights:
    """Tests for ConfidenceWeights configuration."""
    
    def test_default_weights(self):
        """Test that default confidence weights are correct."""
        weights = ConfidenceWeights()
        
        assert weights.get_weight(DataSource.GOVERNMENT) == 1.0
        assert weights.get_weight(DataSource.WHOIS) == 0.8
        assert weights.get_weight(DataSource.GOOGLE_REVIEWS) == 0.6
        assert weights.get_weight(DataSource.YELP) == 0.6
        assert weights.get_weight(DataSource.FACEBOOK) == 0.6
        assert weights.get_weight(DataSource.LINKEDIN) == 0.6
        assert weights.get_weight(DataSource.PHOTOS) == 0.4
        assert weights.get_weight(DataSource.WAYBACK) == 0.4
    
    def test_get_weight_for_unknown_source(self):
        """Test getting weight for an unknown source returns default."""
        weights = ConfidenceWeights()
        weights.weights = {}  # Clear all weights
        
        # Should return default weight of 0.5
        assert weights.get_weight(DataSource.GOVERNMENT) == 0.5


class TestRateLimitConfig:
    """Tests for RateLimitConfig."""
    
    def test_default_rate_limit_config(self):
        """Test default rate limit configuration."""
        config = RateLimitConfig()
        
        assert config.requestsPerSecond == 10.0
        assert config.exponentialBackoffBase == 1.0
        assert config.maxRetries == 3


class TestTimeoutConfig:
    """Tests for TimeoutConfig."""
    
    def test_default_timeout_config(self):
        """Test default timeout configuration."""
        config = TimeoutConfig()
        
        assert config.dataSourceTimeout == 30
        assert config.httpTimeout == 15


class TestCacheConfig:
    """Tests for CacheConfig."""
    
    def test_default_cache_config(self):
        """Test default cache configuration."""
        config = CacheConfig()
        
        assert config.cacheDuration == 30
        assert config.cacheInvalidationAge == 90
        assert config.cacheDirectory == ".cache"


class TestScoringConfig:
    """Tests for ScoringConfig."""
    
    def test_default_scoring_config(self):
        """Test default scoring configuration."""
        config = ScoringConfig()
        
        assert config.newBusinessMonths == 1
        assert config.oldBusinessMonths == 60
        assert config.conflictThresholdMonths == 12
        assert config.highConfidenceSignals == 3
        assert config.highConfidenceAgreementMonths == 6
        assert config.mediumConfidenceSignals == 2
        assert config.mediumConfidenceAgreementMonths == 12
        assert config.highConfidenceDateRangeMonths == 1
        assert config.lowConfidenceDateRangeMonths == 3


class TestPriorityConfig:
    """Tests for PriorityConfig."""
    
    def test_default_priority_config(self):
        """Test default priority configuration."""
        config = PriorityConfig()
        
        assert config.highPriorityMonths == 6
        assert config.mediumPriorityMonths == 12
        assert config.highPriorityScoreThreshold == 80.0


class TestBatchProcessingConfig:
    """Tests for BatchProcessingConfig."""
    
    def test_default_batch_processing_config(self):
        """Test default batch processing configuration."""
        config = BatchProcessingConfig()
        
        assert config.maxConcurrency == 5
        assert config.progressUpdateInterval == 10


class TestLoggingConfig:
    """Tests for LoggingConfig."""
    
    def test_default_logging_config(self):
        """Test default logging configuration."""
        config = LoggingConfig()
        
        assert config.logLevel == "INFO"
        assert "%(asctime)s" in config.logFormat
        assert config.logFile == "business_age_detection.log"
        assert config.logToConsole is True


class TestUserAgentConfig:
    """Tests for UserAgentConfig."""
    
    def test_default_user_agent_config(self):
        """Test default user agent configuration."""
        config = UserAgentConfig()
        
        assert "BusinessAgeDetectionTool" in config.userAgent
        assert config.contactEmail == "admin@example.com"


class TestConfig:
    """Tests for main Config class."""
    
    def test_load_default_config(self):
        """Test loading default configuration."""
        config = Config.load_default()
        
        assert isinstance(config.rateLimit, RateLimitConfig)
        assert isinstance(config.timeout, TimeoutConfig)
        assert isinstance(config.cache, CacheConfig)
        assert isinstance(config.confidenceWeights, ConfidenceWeights)
        assert isinstance(config.scoring, ScoringConfig)
        assert isinstance(config.priority, PriorityConfig)
        assert isinstance(config.batchProcessing, BatchProcessingConfig)
        assert isinstance(config.logging, LoggingConfig)
        assert isinstance(config.userAgent, UserAgentConfig)
    
    def test_load_from_dict(self):
        """Test loading configuration from dictionary."""
        config_dict = {
            "rateLimit": {
                "requestsPerSecond": 5.0,
                "maxRetries": 5
            },
            "timeout": {
                "dataSourceTimeout": 60
            }
        }
        
        config = Config.load_from_dict(config_dict)
        
        assert config.rateLimit.requestsPerSecond == 5.0
        assert config.rateLimit.maxRetries == 5
        assert config.timeout.dataSourceTimeout == 60
        # Other fields should have defaults
        assert config.cache.cacheDuration == 30
    
    def test_config_access_chain(self):
        """Test accessing nested configuration values."""
        config = Config.load_default()
        
        # Test accessing deeply nested values
        assert config.confidenceWeights.get_weight(DataSource.GOVERNMENT) == 1.0
        assert config.scoring.newBusinessMonths == 1
        assert config.priority.highPriorityMonths == 6
