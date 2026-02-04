"""
Configuration settings for the Business Age Detection and Scoring Tool.

This module defines all configurable parameters including rate limits,
timeouts, cache duration, and confidence weights for different data sources.
"""

from typing import Dict
from pydantic import BaseModel, Field
from src.models import DataSource


class RateLimitConfig(BaseModel):
    """Rate limiting configuration."""
    requestsPerSecond: float = Field(
        10.0,
        description="Maximum requests per second per data source"
    )
    exponentialBackoffBase: float = Field(
        1.0,
        description="Base delay in seconds for exponential backoff"
    )
    maxRetries: int = Field(
        3,
        description="Maximum number of retry attempts"
    )


class TimeoutConfig(BaseModel):
    """Timeout configuration."""
    dataSourceTimeout: int = Field(
        30,
        description="Timeout in seconds for data source requests"
    )
    httpTimeout: int = Field(
        15,
        description="Timeout in seconds for HTTP requests"
    )


class CacheConfig(BaseModel):
    """Cache configuration."""
    cacheDuration: int = Field(
        30,
        description="Cache duration in days before data is considered stale"
    )
    cacheInvalidationAge: int = Field(
        90,
        description="Age in days after which cached data is automatically invalidated"
    )
    cacheDirectory: str = Field(
        ".cache",
        description="Directory for cache storage"
    )


class ConfidenceWeights(BaseModel):
    """Confidence weights for different data sources."""
    weights: Dict[DataSource, float] = Field(
        default_factory=lambda: {
            DataSource.GOVERNMENT: 1.0,
            DataSource.WHOIS: 0.8,
            DataSource.GOOGLE_REVIEWS: 0.6,
            DataSource.YELP: 0.6,
            DataSource.FACEBOOK: 0.6,
            DataSource.LINKEDIN: 0.6,
            DataSource.PHOTOS: 0.4,
            DataSource.WAYBACK: 0.4,
        },
        description="Confidence weights for each data source"
    )
    
    def get_weight(self, source: DataSource) -> float:
        """Get confidence weight for a specific data source."""
        return self.weights.get(source, 0.5)


class ScoringConfig(BaseModel):
    """Scoring configuration."""
    newBusinessMonths: int = Field(
        1,
        description="Age in months for score = 100"
    )
    oldBusinessMonths: int = Field(
        60,
        description="Age in months for score = 0"
    )
    conflictThresholdMonths: int = Field(
        12,
        description="Threshold in months for detecting signal conflicts"
    )
    highConfidenceSignals: int = Field(
        3,
        description="Minimum signals for high confidence"
    )
    highConfidenceAgreementMonths: int = Field(
        6,
        description="Maximum months difference for high confidence agreement"
    )
    mediumConfidenceSignals: int = Field(
        2,
        description="Minimum signals for medium confidence"
    )
    mediumConfidenceAgreementMonths: int = Field(
        12,
        description="Maximum months difference for medium confidence agreement"
    )
    highConfidenceDateRangeMonths: int = Field(
        1,
        description="Date range margin in months for high confidence"
    )
    lowConfidenceDateRangeMonths: int = Field(
        3,
        description="Date range margin in months for low/medium confidence"
    )


class PriorityConfig(BaseModel):
    """Priority flag configuration."""
    highPriorityMonths: int = Field(
        6,
        description="Age threshold in months for high priority"
    )
    mediumPriorityMonths: int = Field(
        12,
        description="Age threshold in months for medium priority"
    )
    highPriorityScoreThreshold: float = Field(
        80.0,
        description="Newness score threshold for high priority regardless of age"
    )


class BatchProcessingConfig(BaseModel):
    """Batch processing configuration."""
    maxConcurrency: int = Field(
        5,
        description="Maximum number of concurrent data collection operations"
    )
    progressUpdateInterval: int = Field(
        10,
        description="Number of businesses between progress updates"
    )


class LoggingConfig(BaseModel):
    """Logging configuration."""
    logLevel: str = Field(
        "INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    logFormat: str = Field(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log message format"
    )
    logFile: str = Field(
        "business_age_detection.log",
        description="Log file path"
    )
    logToConsole: bool = Field(
        True,
        description="Whether to log to console in addition to file"
    )


class UserAgentConfig(BaseModel):
    """User agent configuration for HTTP requests."""
    userAgent: str = Field(
        "BusinessAgeDetectionTool/0.1.0 (Contact: admin@example.com)",
        description="User agent string for HTTP requests"
    )
    contactEmail: str = Field(
        "admin@example.com",
        description="Contact email for the system"
    )


class Config(BaseModel):
    """
    Main configuration class for the Business Age Detection and Scoring Tool.
    
    This class aggregates all configuration settings and provides a single
    point of access for configuration throughout the system.
    """
    rateLimit: RateLimitConfig = Field(default_factory=RateLimitConfig)
    timeout: TimeoutConfig = Field(default_factory=TimeoutConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    confidenceWeights: ConfidenceWeights = Field(default_factory=ConfidenceWeights)
    scoring: ScoringConfig = Field(default_factory=ScoringConfig)
    priority: PriorityConfig = Field(default_factory=PriorityConfig)
    batchProcessing: BatchProcessingConfig = Field(default_factory=BatchProcessingConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    userAgent: UserAgentConfig = Field(default_factory=UserAgentConfig)
    
    @classmethod
    def load_default(cls) -> "Config":
        """Load default configuration."""
        return cls()
    
    @classmethod
    def load_from_dict(cls, config_dict: Dict) -> "Config":
        """Load configuration from dictionary."""
        return cls(**config_dict)


# Global configuration instance
config = Config.load_default()
