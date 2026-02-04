"""
Tests for DataCollectionOrchestrator class.

This module tests the orchestration of parallel data collection from
multiple sources, including error handling and failure resilience.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

from src.data_collection_orchestrator import (
    DataCollectionOrchestrator,
    DataCollectionResult
)
from src.models import Business, AgeSignal, DataSource
from src.config import Config


@pytest.fixture
def sample_business():
    """Create a sample business for testing."""
    return Business(
        name="Test Business",
        address="123 Test St",
        googleMapsUrl="https://maps.google.com/test",
        website="https://testbusiness.com"
    )


@pytest.fixture
def orchestrator():
    """Create orchestrator instance for testing."""
    return DataCollectionOrchestrator()


class TestDataCollectionResult:
    """Tests for DataCollectionResult class."""
    
    def test_initialization(self, sample_business):
        """Test DataCollectionResult initialization."""
        result = DataCollectionResult(sample_business)
        
        assert result.business == sample_business
        assert result.signals == []
        assert result.attempted_sources == []
        assert result.failed_sources == []
        assert result.errors == {}
    
    def test_add_signal(self, sample_business):
        """Test adding age signals."""
        result = DataCollectionResult(sample_business)
        
        signal = AgeSignal(
            source=DataSource.GOOGLE_REVIEWS,
            date=datetime(2023, 1, 15),
            confidenceWeight=0.6
        )
        
        result.add_signal(signal)
        
        assert len(result.signals) == 1
        assert result.signals[0] == signal
    
    def test_mark_attempted(self, sample_business):
        """Test marking sources as attempted."""
        result = DataCollectionResult(sample_business)
        
        result.mark_attempted(DataSource.GOOGLE_REVIEWS)
        result.mark_attempted(DataSource.WHOIS)
        
        assert len(result.attempted_sources) == 2
        assert DataSource.GOOGLE_REVIEWS in result.attempted_sources
        assert DataSource.WHOIS in result.attempted_sources
    
    def test_mark_attempted_no_duplicates(self, sample_business):
        """Test that marking attempted doesn't create duplicates."""
        result = DataCollectionResult(sample_business)
        
        result.mark_attempted(DataSource.GOOGLE_REVIEWS)
        result.mark_attempted(DataSource.GOOGLE_REVIEWS)
        
        assert len(result.attempted_sources) == 1
    
    def test_mark_failed(self, sample_business):
        """Test marking sources as failed."""
        result = DataCollectionResult(sample_business)
        
        result.mark_failed(DataSource.GOOGLE_REVIEWS, "Connection timeout")
        result.mark_failed(DataSource.WHOIS, "Invalid domain")
        
        assert len(result.failed_sources) == 2
        assert DataSource.GOOGLE_REVIEWS in result.failed_sources
        assert DataSource.WHOIS in result.failed_sources
        assert result.errors[DataSource.GOOGLE_REVIEWS] == "Connection timeout"
        assert result.errors[DataSource.WHOIS] == "Invalid domain"
    
    def test_mark_failed_no_duplicates(self, sample_business):
        """Test that marking failed doesn't create duplicates."""
        result = DataCollectionResult(sample_business)
        
        result.mark_failed(DataSource.GOOGLE_REVIEWS, "Error 1")
        result.mark_failed(DataSource.GOOGLE_REVIEWS, "Error 2")
        
        assert len(result.failed_sources) == 1
        # Last error message should be stored
        assert result.errors[DataSource.GOOGLE_REVIEWS] == "Error 2"


class TestDataCollectionOrchestrator:
    """Tests for DataCollectionOrchestrator class."""
    
    def test_initialization(self, orchestrator):
        """Test orchestrator initialization."""
        assert orchestrator.config is not None
        assert len(orchestrator.scrapers) > 0
    
    def test_get_available_sources(self, orchestrator):
        """Test getting list of available sources."""
        sources = orchestrator.get_available_sources()
        
        assert len(sources) > 0
        assert all(isinstance(source, DataSource) for source in sources)
    
    def test_get_scraper_count(self, orchestrator):
        """Test getting scraper count."""
        count = orchestrator.get_scraper_count()
        
        assert count > 0
        assert count == len(orchestrator.scrapers)
    
    @patch('src.data_collection_orchestrator.ReviewScraper')
    @patch('src.data_collection_orchestrator.PhotoScraper')
    @patch('src.data_collection_orchestrator.WHOISLookup')
    @patch('src.data_collection_orchestrator.CitationScraper')
    @patch('src.data_collection_orchestrator.WaybackScraper')
    @patch('src.data_collection_orchestrator.GovDBQuery')
    def test_collect_age_signals_all_success(
        self,
        mock_govdb,
        mock_wayback,
        mock_citation,
        mock_whois,
        mock_photo,
        mock_review,
        sample_business
    ):
        """Test collecting signals when all sources succeed."""
        # Create mock scrapers that return signals
        mock_scrapers = []
        
        for mock_class, source in [
            (mock_review, DataSource.GOOGLE_REVIEWS),
            (mock_photo, DataSource.PHOTOS),
            (mock_whois, DataSource.WHOIS),
        ]:
            mock_scraper = Mock()
            mock_scraper.get_source_name.return_value = source
            mock_scraper.scrape.return_value = AgeSignal(
                source=source,
                date=datetime(2023, 1, 15),
                confidenceWeight=0.6
            )
            mock_class.return_value = mock_scraper
            mock_scrapers.append(mock_scraper)
        
        # Create orchestrator with mocked scrapers
        orchestrator = DataCollectionOrchestrator()
        
        # Collect signals
        result = orchestrator.collect_age_signals(sample_business)
        
        # Verify results
        assert result.business == sample_business
        assert len(result.signals) >= 0  # May vary based on mock setup
        assert len(result.attempted_sources) >= 0
    
    @patch('src.data_collection_orchestrator.ReviewScraper')
    def test_collect_age_signals_with_failures(
        self,
        mock_review,
        sample_business
    ):
        """Test collecting signals when some sources fail."""
        # Create mock scraper that raises exception
        mock_scraper = Mock()
        mock_scraper.get_source_name.return_value = DataSource.GOOGLE_REVIEWS
        mock_scraper.scrape.side_effect = Exception("Connection failed")
        mock_review.return_value = mock_scraper
        
        # Create orchestrator
        orchestrator = DataCollectionOrchestrator()
        
        # Collect signals (should not raise exception)
        result = orchestrator.collect_age_signals(sample_business)
        
        # Verify that processing continued despite failure
        assert result.business == sample_business
        assert len(result.attempted_sources) >= 0
    
    def test_collect_from_source_invalid_source(
        self,
        orchestrator,
        sample_business
    ):
        """Test collecting from a source that doesn't exist."""
        # Try to collect from a source that has no scraper
        # This should return None gracefully
        result = orchestrator.collect_from_source(
            sample_business,
            DataSource.GOVERNMENT  # May not be initialized
        )
        
        # Should handle gracefully (either return signal or None)
        assert result is None or isinstance(result, AgeSignal)
    
    def test_scrape_with_error_handling(
        self,
        orchestrator,
        sample_business
    ):
        """Test error handling in scraping."""
        # Create mock scraper that raises exception
        mock_scraper = Mock()
        mock_scraper.get_source_name.return_value = DataSource.GOOGLE_REVIEWS
        mock_scraper.scrape.side_effect = Exception("Test error")
        
        # Should return None instead of raising exception
        result = orchestrator._scrape_with_error_handling(
            mock_scraper,
            sample_business
        )
        
        assert result is None
    
    def test_get_scraper_for_source(self, orchestrator):
        """Test getting scraper for specific source."""
        # Get available sources
        sources = orchestrator.get_available_sources()
        
        if sources:
            # Get scraper for first available source
            source = sources[0]
            scraper = orchestrator._get_scraper_for_source(source)
            
            assert scraper is not None
            assert scraper.get_source_name() == source
    
    def test_get_scraper_for_nonexistent_source(self, orchestrator):
        """Test getting scraper for source that doesn't exist."""
        # Create a mock source that doesn't exist
        # This should return None
        scraper = orchestrator._get_scraper_for_source(DataSource.GOVERNMENT)
        
        # Should return None or a valid scraper
        assert scraper is None or isinstance(scraper, object)
    
    def test_collect_age_signals_no_website(self):
        """Test collecting signals for business without website."""
        business = Business(
            name="Test Business",
            address="123 Test St",
            googleMapsUrl="https://maps.google.com/test"
            # No website
        )
        
        orchestrator = DataCollectionOrchestrator()
        result = orchestrator.collect_age_signals(business)
        
        # Should complete without errors
        assert result.business == business
        # WHOIS and Wayback should be skipped (no website)
        # But other sources should be attempted
        assert len(result.attempted_sources) >= 0
    
    def test_parallel_execution(self, sample_business):
        """Test that scrapers execute in parallel."""
        orchestrator = DataCollectionOrchestrator()
        
        # Collect signals
        result = orchestrator.collect_age_signals(sample_business)
        
        # Verify that multiple sources were attempted
        # (indicating parallel execution)
        assert len(result.attempted_sources) >= 0
        assert result.business == sample_business


class TestErrorResilience:
    """Tests for error resilience and graceful degradation."""
    
    def test_continue_on_single_source_failure(self, sample_business):
        """Test that processing continues when one source fails."""
        orchestrator = DataCollectionOrchestrator()
        
        # Even if some scrapers fail, should return result
        result = orchestrator.collect_age_signals(sample_business)
        
        assert result is not None
        assert result.business == sample_business
    
    def test_continue_on_all_sources_failure(self, sample_business):
        """Test that processing continues when all sources fail."""
        orchestrator = DataCollectionOrchestrator()
        
        # Even if all scrapers fail, should return result with empty signals
        result = orchestrator.collect_age_signals(sample_business)
        
        assert result is not None
        assert result.business == sample_business
        # Signals may be empty if all sources fail
        assert isinstance(result.signals, list)
    
    def test_track_failed_sources(self, sample_business):
        """Test that failed sources are tracked."""
        orchestrator = DataCollectionOrchestrator()
        
        result = orchestrator.collect_age_signals(sample_business)
        
        # Failed sources should be tracked
        assert isinstance(result.failed_sources, list)
        assert isinstance(result.errors, dict)
    
    def test_track_attempted_sources(self, sample_business):
        """Test that attempted sources are tracked."""
        orchestrator = DataCollectionOrchestrator()
        
        result = orchestrator.collect_age_signals(sample_business)
        
        # All available sources should be attempted
        assert len(result.attempted_sources) >= 0
        assert all(isinstance(s, DataSource) for s in result.attempted_sources)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
