"""
Unit tests for the CacheManager class.

Tests cover:
- Cache storage and retrieval
- Cache freshness checking (< 30 days)
- Auto-invalidation of old cache (> 90 days)
- Cache bypass functionality
- Error handling
"""

import json
import pytest
import tempfile
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from src.cache_manager import CacheManager
from src.models import AgeSignal, DataSource
from src.config import config


@pytest.fixture
def temp_cache_dir():
    """Create a temporary cache directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def cache_manager(temp_cache_dir):
    """Create a CacheManager instance with temporary directory."""
    return CacheManager(cache_directory=temp_cache_dir)


@pytest.fixture
def sample_signals():
    """Create sample age signals for testing."""
    return [
        AgeSignal(
            source=DataSource.GOOGLE_REVIEWS,
            date=datetime(2023, 6, 15),
            confidenceWeight=0.6,
            collectedAt=datetime.now(),
            metadata={'review_count': 5}
        ),
        AgeSignal(
            source=DataSource.WHOIS,
            date=datetime(2023, 5, 1),
            confidenceWeight=0.8,
            collectedAt=datetime.now(),
            metadata={'registrar': 'GoDaddy'}
        )
    ]


class TestCacheManagerInitialization:
    """Test CacheManager initialization."""
    
    def test_init_creates_cache_directory(self, temp_cache_dir):
        """Test that initialization creates the cache directory."""
        cache_dir = Path(temp_cache_dir) / "new_cache"
        assert not cache_dir.exists()
        
        manager = CacheManager(cache_directory=str(cache_dir))
        assert cache_dir.exists()
        assert cache_dir.is_dir()
    
    def test_init_with_existing_directory(self, temp_cache_dir):
        """Test initialization with an existing directory."""
        manager = CacheManager(cache_directory=temp_cache_dir)
        assert Path(temp_cache_dir).exists()
    
    def test_init_uses_config_default(self):
        """Test that initialization uses config default if no directory provided."""
        manager = CacheManager()
        assert manager.cache_directory == Path(config.cache.cacheDirectory)


class TestCacheStorage:
    """Test cache storage functionality."""
    
    def test_store_cached_signals(self, cache_manager, sample_signals):
        """Test storing signals in cache."""
        business_id = "test_business_123"
        cache_manager.storeCachedSignals(business_id, sample_signals)
        
        # Verify cache file was created
        cache_file = cache_manager._get_cache_file_path(business_id)
        assert cache_file.exists()
        
        # Verify cache file content
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)
        
        assert cache_data['business_id'] == business_id
        assert 'timestamp' in cache_data
        assert len(cache_data['signals']) == 2
        assert cache_data['signals'][0]['source'] == 'GOOGLE_REVIEWS'
        assert cache_data['signals'][1]['source'] == 'WHOIS'
    
    def test_store_with_custom_timestamp(self, cache_manager, sample_signals):
        """Test storing signals with a custom timestamp."""
        business_id = "test_business_456"
        custom_timestamp = datetime(2024, 1, 1, 12, 0, 0)
        
        cache_manager.storeCachedSignals(
            business_id,
            sample_signals,
            timestamp=custom_timestamp
        )
        
        cache_file = cache_manager._get_cache_file_path(business_id)
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)
        
        assert cache_data['timestamp'] == custom_timestamp.isoformat()
    
    def test_store_empty_signals(self, cache_manager):
        """Test that storing empty signals list does nothing."""
        business_id = "test_business_789"
        cache_manager.storeCachedSignals(business_id, [])
        
        cache_file = cache_manager._get_cache_file_path(business_id)
        assert not cache_file.exists()
    
    def test_store_overwrites_existing_cache(self, cache_manager, sample_signals):
        """Test that storing signals overwrites existing cache."""
        business_id = "test_business_overwrite"
        
        # Store initial signals
        cache_manager.storeCachedSignals(business_id, sample_signals)
        
        # Store new signals
        new_signals = [
            AgeSignal(
                source=DataSource.YELP,
                date=datetime(2023, 7, 1),
                confidenceWeight=0.6,
                collectedAt=datetime.now()
            )
        ]
        cache_manager.storeCachedSignals(business_id, new_signals)
        
        # Verify only new signals are in cache
        cache_file = cache_manager._get_cache_file_path(business_id)
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)
        
        assert len(cache_data['signals']) == 1
        assert cache_data['signals'][0]['source'] == 'YELP'


class TestCacheRetrieval:
    """Test cache retrieval functionality."""
    
    def test_get_cached_signals_fresh(self, cache_manager, sample_signals):
        """Test retrieving fresh cached signals (< 30 days)."""
        business_id = "test_business_fresh"
        
        # Store signals with recent timestamp
        recent_timestamp = datetime.now() - timedelta(days=15)
        cache_manager.storeCachedSignals(business_id, sample_signals, recent_timestamp)
        
        # Retrieve cached signals
        cached_signals = cache_manager.getCachedSignals(business_id)
        
        assert cached_signals is not None
        assert len(cached_signals) == 2
        assert cached_signals[0].source == DataSource.GOOGLE_REVIEWS
        assert cached_signals[1].source == DataSource.WHOIS
    
    def test_get_cached_signals_stale(self, cache_manager, sample_signals):
        """Test that stale cache (> 30 days) returns None."""
        business_id = "test_business_stale"
        
        # Store signals with old timestamp (35 days ago)
        old_timestamp = datetime.now() - timedelta(days=35)
        cache_manager.storeCachedSignals(business_id, sample_signals, old_timestamp)
        
        # Retrieve cached signals
        cached_signals = cache_manager.getCachedSignals(business_id)
        
        assert cached_signals is None
    
    def test_get_cached_signals_auto_invalidate(self, cache_manager, sample_signals):
        """Test that very old cache (> 90 days) is auto-invalidated."""
        business_id = "test_business_very_old"
        
        # Store signals with very old timestamp (100 days ago)
        very_old_timestamp = datetime.now() - timedelta(days=100)
        cache_manager.storeCachedSignals(business_id, sample_signals, very_old_timestamp)
        
        # Verify cache file exists
        cache_file = cache_manager._get_cache_file_path(business_id)
        assert cache_file.exists()
        
        # Retrieve cached signals (should auto-invalidate)
        cached_signals = cache_manager.getCachedSignals(business_id)
        
        assert cached_signals is None
        assert not cache_file.exists()  # Cache file should be deleted
    
    def test_get_cached_signals_nonexistent(self, cache_manager):
        """Test retrieving cache for non-existent business."""
        cached_signals = cache_manager.getCachedSignals("nonexistent_business")
        assert cached_signals is None
    
    def test_get_cached_signals_bypass_cache(self, cache_manager, sample_signals):
        """Test that bypass_cache flag ignores cache."""
        business_id = "test_business_bypass"
        
        # Store fresh signals
        cache_manager.storeCachedSignals(business_id, sample_signals)
        
        # Retrieve with bypass flag
        cached_signals = cache_manager.getCachedSignals(business_id, bypass_cache=True)
        
        assert cached_signals is None
    
    def test_get_cached_signals_corrupted_file(self, cache_manager):
        """Test handling of corrupted cache file."""
        business_id = "test_business_corrupted"
        cache_file = cache_manager._get_cache_file_path(business_id)
        
        # Create corrupted cache file
        with open(cache_file, 'w') as f:
            f.write("{ invalid json }")
        
        cached_signals = cache_manager.getCachedSignals(business_id)
        assert cached_signals is None
    
    def test_get_cached_signals_missing_timestamp(self, cache_manager):
        """Test handling of cache file without timestamp."""
        business_id = "test_business_no_timestamp"
        cache_file = cache_manager._get_cache_file_path(business_id)
        
        # Create cache file without timestamp
        with open(cache_file, 'w') as f:
            json.dump({'business_id': business_id, 'signals': []}, f)
        
        cached_signals = cache_manager.getCachedSignals(business_id)
        assert cached_signals is None


class TestCacheInvalidation:
    """Test cache invalidation functionality."""
    
    def test_invalidate_cache(self, cache_manager, sample_signals):
        """Test manual cache invalidation."""
        business_id = "test_business_invalidate"
        
        # Store signals
        cache_manager.storeCachedSignals(business_id, sample_signals)
        cache_file = cache_manager._get_cache_file_path(business_id)
        assert cache_file.exists()
        
        # Invalidate cache
        cache_manager.invalidateCache(business_id)
        assert not cache_file.exists()
    
    def test_invalidate_nonexistent_cache(self, cache_manager):
        """Test invalidating non-existent cache (should not raise error)."""
        cache_manager.invalidateCache("nonexistent_business")
        # Should complete without error


class TestCacheStats:
    """Test cache statistics functionality."""
    
    def test_get_cache_stats_empty(self, cache_manager):
        """Test cache stats with empty cache."""
        stats = cache_manager.get_cache_stats()
        
        assert stats['total_entries'] == 0
        assert stats['fresh_entries'] == 0
        assert stats['stale_entries'] == 0
        assert stats['old_entries'] == 0
        assert stats['invalid_entries'] == 0
    
    def test_get_cache_stats_with_entries(self, cache_manager, sample_signals):
        """Test cache stats with various cache entries."""
        # Fresh entry (15 days old)
        cache_manager.storeCachedSignals(
            "business_fresh",
            sample_signals,
            datetime.now() - timedelta(days=15)
        )
        
        # Stale entry (45 days old)
        cache_manager.storeCachedSignals(
            "business_stale",
            sample_signals,
            datetime.now() - timedelta(days=45)
        )
        
        # Old entry (100 days old)
        cache_manager.storeCachedSignals(
            "business_old",
            sample_signals,
            datetime.now() - timedelta(days=100)
        )
        
        stats = cache_manager.get_cache_stats()
        
        assert stats['total_entries'] == 3
        assert stats['fresh_entries'] == 1
        assert stats['stale_entries'] == 1
        assert stats['old_entries'] == 1
        assert stats['invalid_entries'] == 0


class TestClearOldCache:
    """Test clearing old cache entries."""
    
    def test_clear_old_cache(self, cache_manager, sample_signals):
        """Test clearing cache entries older than 90 days."""
        # Fresh entry (15 days old)
        cache_manager.storeCachedSignals(
            "business_fresh",
            sample_signals,
            datetime.now() - timedelta(days=15)
        )
        
        # Old entry (100 days old)
        cache_manager.storeCachedSignals(
            "business_old",
            sample_signals,
            datetime.now() - timedelta(days=100)
        )
        
        # Clear old cache
        cleared_count = cache_manager.clear_old_cache()
        
        assert cleared_count == 1
        
        # Verify fresh entry still exists
        fresh_file = cache_manager._get_cache_file_path("business_fresh")
        assert fresh_file.exists()
        
        # Verify old entry was deleted
        old_file = cache_manager._get_cache_file_path("business_old")
        assert not old_file.exists()
    
    def test_clear_old_cache_empty(self, cache_manager):
        """Test clearing old cache with no entries."""
        cleared_count = cache_manager.clear_old_cache()
        assert cleared_count == 0


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_cache_at_30_day_boundary(self, cache_manager, sample_signals):
        """Test cache exactly at 30 day boundary (should be stale)."""
        business_id = "test_business_30days"
        
        # Store signals exactly 30 days ago
        timestamp = datetime.now() - timedelta(days=30, hours=1)
        cache_manager.storeCachedSignals(business_id, sample_signals, timestamp)
        
        cached_signals = cache_manager.getCachedSignals(business_id)
        assert cached_signals is None
    
    def test_cache_at_90_day_boundary(self, cache_manager, sample_signals):
        """Test cache exactly at 90 day boundary (should be auto-invalidated)."""
        business_id = "test_business_90days"
        
        # Store signals exactly 90 days ago
        timestamp = datetime.now() - timedelta(days=90, hours=1)
        cache_manager.storeCachedSignals(business_id, sample_signals, timestamp)
        
        cache_file = cache_manager._get_cache_file_path(business_id)
        assert cache_file.exists()
        
        cached_signals = cache_manager.getCachedSignals(business_id)
        assert cached_signals is None
        assert not cache_file.exists()
    
    def test_signal_with_all_metadata_types(self, cache_manager):
        """Test caching signals with various metadata types."""
        business_id = "test_business_metadata"
        
        signals = [
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2023, 6, 15),
                confidenceWeight=0.6,
                collectedAt=datetime.now(),
                metadata={
                    'string': 'value',
                    'number': 42,
                    'float': 3.14,
                    'boolean': True,
                    'null': None,
                    'list': [1, 2, 3],
                    'dict': {'nested': 'value'}
                }
            )
        ]
        
        cache_manager.storeCachedSignals(business_id, signals)
        cached_signals = cache_manager.getCachedSignals(business_id)
        
        assert cached_signals is not None
        assert len(cached_signals) == 1
        assert cached_signals[0].metadata['string'] == 'value'
        assert cached_signals[0].metadata['number'] == 42
        assert cached_signals[0].metadata['float'] == 3.14
        assert cached_signals[0].metadata['boolean'] is True
        assert cached_signals[0].metadata['null'] is None
        assert cached_signals[0].metadata['list'] == [1, 2, 3]
        assert cached_signals[0].metadata['dict'] == {'nested': 'value'}


class TestRequirementValidation:
    """Test that implementation meets specific requirements."""
    
    def test_requirement_12_1_cache_within_30_days(self, cache_manager, sample_signals):
        """
        Requirement 12.1: When a business has been analyzed within the last 30 days,
        the system shall use cached age signals instead of re-scraping.
        """
        business_id = "test_req_12_1"
        
        # Store signals 20 days ago
        timestamp = datetime.now() - timedelta(days=20)
        cache_manager.storeCachedSignals(business_id, sample_signals, timestamp)
        
        # Should return cached signals
        cached_signals = cache_manager.getCachedSignals(business_id)
        assert cached_signals is not None
        assert len(cached_signals) == 2
    
    def test_requirement_12_2_store_with_timestamps(self, cache_manager, sample_signals):
        """
        Requirement 12.2: The system shall store cached age signals with timestamps
        indicating when they were collected.
        """
        business_id = "test_req_12_2"
        cache_manager.storeCachedSignals(business_id, sample_signals)
        
        cache_file = cache_manager._get_cache_file_path(business_id)
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)
        
        # Verify timestamp is stored
        assert 'timestamp' in cache_data
        timestamp = datetime.fromisoformat(cache_data['timestamp'])
        assert isinstance(timestamp, datetime)
        
        # Verify each signal has collectedAt timestamp
        for signal_data in cache_data['signals']:
            assert 'collectedAt' in signal_data
            collected_at = datetime.fromisoformat(signal_data['collectedAt'])
            assert isinstance(collected_at, datetime)
    
    def test_requirement_12_3_bypass_cache_on_refresh(self, cache_manager, sample_signals):
        """
        Requirement 12.3: When a user explicitly requests a refresh, the system
        shall bypass the cache and re-scrape all age signals.
        """
        business_id = "test_req_12_3"
        
        # Store fresh signals
        cache_manager.storeCachedSignals(business_id, sample_signals)
        
        # Request with bypass flag (refresh)
        cached_signals = cache_manager.getCachedSignals(business_id, bypass_cache=True)
        assert cached_signals is None
    
    def test_requirement_12_4_auto_invalidate_90_days(self, cache_manager, sample_signals):
        """
        Requirement 12.4: The system shall automatically invalidate cached data
        older than 90 days.
        """
        business_id = "test_req_12_4"
        
        # Store signals 95 days ago
        timestamp = datetime.now() - timedelta(days=95)
        cache_manager.storeCachedSignals(business_id, sample_signals, timestamp)
        
        cache_file = cache_manager._get_cache_file_path(business_id)
        assert cache_file.exists()
        
        # Attempt to retrieve (should auto-invalidate)
        cached_signals = cache_manager.getCachedSignals(business_id)
        assert cached_signals is None
        assert not cache_file.exists()
    
    def test_requirement_12_5_indicate_cached_data_usage(self, cache_manager, sample_signals):
        """
        Requirement 12.5: When cached data is used, the system shall indicate this
        in the supporting evidence.
        
        Note: This test verifies that cached signals retain their collectedAt
        timestamps, which can be used to indicate cache usage in supporting evidence.
        """
        business_id = "test_req_12_5"
        
        # Store signals with specific collection time
        collection_time = datetime.now() - timedelta(days=10)
        for signal in sample_signals:
            signal.collectedAt = collection_time
        
        cache_manager.storeCachedSignals(business_id, sample_signals)
        
        # Retrieve cached signals
        cached_signals = cache_manager.getCachedSignals(business_id)
        
        assert cached_signals is not None
        # Verify collectedAt timestamps are preserved
        for signal in cached_signals:
            # Allow small time difference due to serialization
            time_diff = abs((signal.collectedAt - collection_time).total_seconds())
            assert time_diff < 1  # Less than 1 second difference
