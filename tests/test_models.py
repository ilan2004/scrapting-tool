"""
Unit tests for data models.

Tests the core data structures to ensure they validate correctly
and handle edge cases appropriately.
"""

import pytest
from datetime import datetime
from src.models import (
    Business,
    AgeSignal,
    DataSource,
    ScoredBusiness,
    ProcessingJob,
    ConfidenceLevel,
    PriorityFlag,
    JobStatus,
    DateRange,
    SupportingEvidence,
)


class TestBusiness:
    """Tests for Business model."""
    
    def test_business_with_required_fields(self):
        """Test creating a business with only required fields."""
        business = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        assert business.name == "Test Company"
        assert business.address == "123 Main St"
        assert business.googleMapsUrl == "https://maps.google.com/test"
        assert business.id is not None
        assert len(business.id) == 16  # SHA256 hash truncated to 16 chars
    
    def test_business_with_optional_fields(self):
        """Test creating a business with optional fields."""
        business = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test",
            website="https://example.com",
            phone="555-1234",
            email="test@example.com",
            category="Restaurant"
        )
        
        assert business.website == "https://example.com"
        assert business.phone == "555-1234"
        assert business.email == "test@example.com"
        assert business.category == "Restaurant"
    
    def test_business_id_generation(self):
        """Test that business ID is generated consistently."""
        business1 = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        business2 = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test2"
        )
        
        # Same name and address should generate same ID
        assert business1.id == business2.id
    
    def test_business_id_case_insensitive(self):
        """Test that business ID generation is case-insensitive."""
        business1 = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        business2 = Business(
            name="TEST COMPANY",
            address="123 MAIN ST",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        assert business1.id == business2.id


class TestAgeSignal:
    """Tests for AgeSignal model."""
    
    def test_age_signal_creation(self):
        """Test creating an age signal."""
        signal = AgeSignal(
            source=DataSource.GOOGLE_REVIEWS,
            date=datetime(2023, 1, 15),
            confidenceWeight=0.6
        )
        
        assert signal.source == DataSource.GOOGLE_REVIEWS
        assert signal.date == datetime(2023, 1, 15)
        assert signal.confidenceWeight == 0.6
        assert signal.collectedAt is not None
        assert isinstance(signal.metadata, dict)
    
    def test_age_signal_with_metadata(self):
        """Test creating an age signal with metadata."""
        signal = AgeSignal(
            source=DataSource.WHOIS,
            date=datetime(2022, 6, 1),
            confidenceWeight=0.8,
            metadata={"registrar": "GoDaddy", "status": "active"}
        )
        
        assert signal.metadata["registrar"] == "GoDaddy"
        assert signal.metadata["status"] == "active"
    
    def test_age_signal_confidence_weight_validation(self):
        """Test that confidence weight must be between 0 and 1."""
        # Valid weights
        AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 1),
            confidenceWeight=0.0
        )
        
        AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 1),
            confidenceWeight=1.0
        )
        
        # Invalid weights
        with pytest.raises(ValueError):
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=-0.1
            )
        
        with pytest.raises(ValueError):
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.1
            )


class TestScoredBusiness:
    """Tests for ScoredBusiness model."""
    
    def test_scored_business_creation(self):
        """Test creating a scored business."""
        business = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        scored = ScoredBusiness(
            business=business,
            newnessScore=85.5,
            confidenceLevel=ConfidenceLevel.HIGH,
            estimatedRegistrationDate=datetime(2023, 6, 1),
            priorityFlag=PriorityFlag.PRIORITY_HIGH
        )
        
        assert scored.business.name == "Test Company"
        assert scored.newnessScore == 85.5
        assert scored.confidenceLevel == ConfidenceLevel.HIGH
        assert scored.priorityFlag == PriorityFlag.PRIORITY_HIGH
    
    def test_scored_business_with_insufficient_data(self):
        """Test scored business with insufficient data (score = -1)."""
        business = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        scored = ScoredBusiness(
            business=business,
            newnessScore=-1,
            confidenceLevel=ConfidenceLevel.NONE,
            priorityFlag=PriorityFlag.PRIORITY_LOW
        )
        
        assert scored.newnessScore == -1
        assert scored.confidenceLevel == ConfidenceLevel.NONE
    
    def test_scored_business_newness_score_validation(self):
        """Test that newness score must be -1 or between 0 and 100."""
        business = Business(
            name="Test Company",
            address="123 Main St",
            googleMapsUrl="https://maps.google.com/test"
        )
        
        # Valid scores
        ScoredBusiness(
            business=business,
            newnessScore=-1,
            confidenceLevel=ConfidenceLevel.NONE,
            priorityFlag=PriorityFlag.PRIORITY_LOW
        )
        
        ScoredBusiness(
            business=business,
            newnessScore=0,
            confidenceLevel=ConfidenceLevel.LOW,
            priorityFlag=PriorityFlag.PRIORITY_LOW
        )
        
        ScoredBusiness(
            business=business,
            newnessScore=100,
            confidenceLevel=ConfidenceLevel.HIGH,
            priorityFlag=PriorityFlag.PRIORITY_HIGH
        )
        
        # Invalid scores
        with pytest.raises(ValueError):
            ScoredBusiness(
                business=business,
                newnessScore=-2,
                confidenceLevel=ConfidenceLevel.NONE,
                priorityFlag=PriorityFlag.PRIORITY_LOW
            )
        
        with pytest.raises(ValueError):
            ScoredBusiness(
                business=business,
                newnessScore=101,
                confidenceLevel=ConfidenceLevel.HIGH,
                priorityFlag=PriorityFlag.PRIORITY_HIGH
            )


class TestProcessingJob:
    """Tests for ProcessingJob model."""
    
    def test_processing_job_creation(self):
        """Test creating a processing job."""
        job = ProcessingJob(
            jobId="test-job-123",
            totalBusinesses=100
        )
        
        assert job.jobId == "test-job-123"
        assert job.totalBusinesses == 100
        assert job.processedCount == 0
        assert job.successCount == 0
        assert job.failedCount == 0
        assert job.status == JobStatus.PENDING
        assert job.startedAt is not None
        assert job.completedAt is None
    
    def test_processing_job_progress_percentage(self):
        """Test progress percentage calculation."""
        job = ProcessingJob(
            jobId="test-job-123",
            totalBusinesses=100,
            processedCount=50
        )
        
        assert job.get_progress_percentage() == 50.0
    
    def test_processing_job_progress_percentage_zero_total(self):
        """Test progress percentage with zero total businesses."""
        job = ProcessingJob(
            jobId="test-job-123",
            totalBusinesses=0
        )
        
        assert job.get_progress_percentage() == 0.0
    
    def test_processing_job_count_validation(self):
        """Test that counts must be non-negative."""
        # Valid counts
        ProcessingJob(
            jobId="test-job-123",
            totalBusinesses=0,
            processedCount=0,
            successCount=0,
            failedCount=0
        )
        
        # Invalid counts
        with pytest.raises(ValueError):
            ProcessingJob(
                jobId="test-job-123",
                totalBusinesses=-1
            )


class TestEnums:
    """Tests for enum types."""
    
    def test_data_source_enum(self):
        """Test DataSource enum values."""
        assert DataSource.GOOGLE_REVIEWS == "GOOGLE_REVIEWS"
        assert DataSource.WHOIS == "WHOIS"
        assert DataSource.GOVERNMENT == "GOVERNMENT"
    
    def test_confidence_level_enum(self):
        """Test ConfidenceLevel enum values."""
        assert ConfidenceLevel.NONE == "NONE"
        assert ConfidenceLevel.LOW == "LOW"
        assert ConfidenceLevel.MEDIUM == "MEDIUM"
        assert ConfidenceLevel.HIGH == "HIGH"
    
    def test_priority_flag_enum(self):
        """Test PriorityFlag enum values."""
        assert PriorityFlag.PRIORITY_HIGH == "PRIORITY_HIGH"
        assert PriorityFlag.PRIORITY_MEDIUM == "PRIORITY_MEDIUM"
        assert PriorityFlag.PRIORITY_LOW == "PRIORITY_LOW"
    
    def test_job_status_enum(self):
        """Test JobStatus enum values."""
        assert JobStatus.PENDING == "PENDING"
        assert JobStatus.RUNNING == "RUNNING"
        assert JobStatus.COMPLETED == "COMPLETED"
        assert JobStatus.FAILED == "FAILED"
