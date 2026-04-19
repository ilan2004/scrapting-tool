"""
Data models for the Business Age Detection and Scoring Tool.

This module defines the core data structures used throughout the system:
- Business: Input data from Google Maps scraper
- AgeSignal: Individual age indicators from various sources
- ScoredBusiness: Output data with age detection results
- ProcessingJob: Batch processing job tracking
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, field_validator
import hashlib


class DataSource(str, Enum):
    """Enumeration of data sources for age signals."""
    GOOGLE_REVIEWS = "GOOGLE_REVIEWS"
    PHOTOS = "PHOTOS"
    WHOIS = "WHOIS"
    YELP = "YELP"
    FACEBOOK = "FACEBOOK"
    LINKEDIN = "LINKEDIN"
    WAYBACK = "WAYBACK"
    GOVERNMENT = "GOVERNMENT"


class ConfidenceLevel(str, Enum):
    """Confidence level for age estimation."""
    NONE = "NONE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class PriorityFlag(str, Enum):
    """Priority flag for lead targeting."""
    PRIORITY_HIGH = "PRIORITY_HIGH"
    PRIORITY_MEDIUM = "PRIORITY_MEDIUM"
    PRIORITY_LOW = "PRIORITY_LOW"


class JobStatus(str, Enum):
    """Status of a processing job."""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Business(BaseModel):
    """
    Business record from Google Maps scraper.
    
    This model represents the input data structure. All fields from the
    Google Maps scraper are preserved, with only name, address, and
    googleMapsUrl being required.
    """
    # Required fields
    name: str = Field(..., description="Business name")
    address: str = Field(..., description="Business address")
    googleMapsUrl: str = Field(..., description="Google Maps URL for the business")
    
    # Optional fields
    website: Optional[str] = Field(None, description="Business website URL")
    phone: Optional[str] = Field(None, description="Business phone number")
    email: Optional[str] = Field(None, description="Business email address")
    category: Optional[str] = Field(None, description="Business category")
    
    # Additional fields from Google Maps scraper (preserved as-is)
    additionalFields: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional fields from Google Maps scraper"
    )
    
    # Generated field
    id: Optional[str] = Field(None, description="Unique business identifier")
    
    def model_post_init(self, __context: Any) -> None:
        """Generate unique ID after model initialization."""
        if self.id is None:
            self.id = self._generate_id()
    
    def _generate_id(self) -> str:
        """Generate unique business ID from name and address hash."""
        combined = f"{self.name.lower().strip()}|{self.address.lower().strip()}"
        return hashlib.sha256(combined.encode()).hexdigest()[:16]
    
    class Config:
        """Pydantic configuration."""
        extra = "allow"  # Allow additional fields from scraper


class AgeSignal(BaseModel):
    """
    Age signal from a specific data source.
    
    Represents a single piece of evidence about when a business was established,
    collected from various online sources.
    """
    source: DataSource = Field(..., description="Data source that provided this signal")
    date: datetime = Field(..., description="Date extracted from the source")
    confidenceWeight: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence weight for this signal (0.0-1.0)"
    )
    collectedAt: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp when this signal was collected"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Source-specific metadata"
    )
    
    @field_validator('confidenceWeight')
    @classmethod
    def validate_confidence_weight(cls, v: float) -> float:
        """Ensure confidence weight is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise ValueError("Confidence weight must be between 0.0 and 1.0")
        return v


class DateRange(BaseModel):
    """Estimated registration date range."""
    start: Optional[datetime] = Field(None, description="Earliest plausible registration date")
    end: Optional[datetime] = Field(None, description="Latest plausible registration date")


class Conflict(BaseModel):
    """Represents a conflict between age signals."""
    signal1: AgeSignal = Field(..., description="First conflicting signal")
    signal2: AgeSignal = Field(..., description="Second conflicting signal")
    monthsDifference: float = Field(..., description="Difference in months between signals")


class SupportingEvidence(BaseModel):
    """Supporting evidence for age estimation."""
    signals: List[AgeSignal] = Field(
        default_factory=list,
        description="All collected age signals"
    )
    conflicts: List[Conflict] = Field(
        default_factory=list,
        description="Detected conflicts between signals"
    )
    attemptedSources: List[DataSource] = Field(
        default_factory=list,
        description="All data sources that were attempted"
    )
    failedSources: List[DataSource] = Field(
        default_factory=list,
        description="Data sources that failed to return data"
    )


class ScoredBusiness(BaseModel):
    """
    Business record with age detection results.
    
    This model extends the Business model with calculated age detection
    fields while preserving all original data.
    """
    # Original business data (all fields preserved)
    business: Business = Field(..., description="Original business record")
    
    # Age detection results
    newnessScore: float = Field(
        ...,
        ge=-1,
        le=100,
        description="Newness score (0-100, or -1 for insufficient data)"
    )
    confidenceLevel: ConfidenceLevel = Field(
        ...,
        description="Confidence level of the age estimation"
    )
    estimatedRegistrationDate: Optional[datetime] = Field(
        None,
        description="Estimated registration date"
    )
    registrationDateRange: DateRange = Field(
        default_factory=DateRange,
        description="Estimated registration date range"
    )
    priorityFlag: PriorityFlag = Field(
        ...,
        description="Priority flag for lead targeting"
    )
    supportingEvidence: SupportingEvidence = Field(
        default_factory=SupportingEvidence,
        description="Supporting evidence for the age estimation"
    )
    
    @field_validator('newnessScore')
    @classmethod
    def validate_newness_score(cls, v: float) -> float:
        """Ensure newness score is -1 or between 0 and 100."""
        if v != -1 and not 0.0 <= v <= 100.0:
            raise ValueError("Newness score must be -1 or between 0.0 and 100.0")
        return v


class ProcessingJob(BaseModel):
    """
    Batch processing job tracking.
    
    Tracks the progress and status of a batch processing operation.
    """
    jobId: str = Field(..., description="Unique job identifier")
    totalBusinesses: int = Field(..., ge=0, description="Total number of businesses to process")
    processedCount: int = Field(0, ge=0, description="Number of businesses processed")
    successCount: int = Field(0, ge=0, description="Number of successfully processed businesses")
    failedCount: int = Field(0, ge=0, description="Number of failed businesses")
    status: JobStatus = Field(JobStatus.PENDING, description="Current job status")
    startedAt: datetime = Field(default_factory=datetime.now, description="Job start timestamp")
    completedAt: Optional[datetime] = Field(None, description="Job completion timestamp")
    errors: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of errors encountered during processing"
    )
    
    @field_validator('processedCount', 'successCount', 'failedCount')
    @classmethod
    def validate_counts(cls, v: int, info) -> int:
        """Ensure counts are non-negative."""
        if v < 0:
            raise ValueError(f"{info.field_name} must be non-negative")
        return v
    
    def get_progress_percentage(self) -> float:
        """Calculate progress percentage."""
        if self.totalBusinesses == 0:
            return 0.0
        return (self.processedCount / self.totalBusinesses) * 100.0
