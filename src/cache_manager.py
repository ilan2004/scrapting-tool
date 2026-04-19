"""
Cache Manager for the Business Age Detection and Scoring Tool.

This module provides file-based JSON caching for age signals to avoid
redundant scraping and respect data source rate limits.
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
import logging

from src.models import AgeSignal, DataSource
from src.config import config


logger = logging.getLogger(__name__)


class CacheManager:
    """
    Manages file-based JSON cache for age signals.
    
    The cache stores age signals with timestamps to avoid re-scraping
    businesses that were recently analyzed. Cache entries are considered
    fresh if collected within the last 30 days and are automatically
    invalidated if older than 90 days.
    """
    
    def __init__(self, cache_directory: Optional[str] = None):
        """
        Initialize the CacheManager.
        
        Args:
            cache_directory: Directory for cache storage. If None, uses
                           the directory from config.
        """
        self.cache_directory = Path(cache_directory or config.cache.cacheDirectory)
        self._ensure_cache_directory()
        logger.info(f"CacheManager initialized with directory: {self.cache_directory}")
    
    def _ensure_cache_directory(self) -> None:
        """Create cache directory if it doesn't exist."""
        try:
            self.cache_directory.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Cache directory ensured: {self.cache_directory}")
        except Exception as e:
            logger.warning(f"Failed to create cache directory: {e}")
    
    def _get_cache_file_path(self, business_id: str) -> Path:
        """
        Get the cache file path for a business ID.
        
        Args:
            business_id: Unique business identifier
            
        Returns:
            Path to the cache file
        """
        return self.cache_directory / f"{business_id}.json"
    
    def getCachedSignals(
        self,
        business_id: str,
        bypass_cache: bool = False
    ) -> Optional[List[AgeSignal]]:
        """
        Retrieve cached age signals for a business.
        
        Returns cached signals only if:
        1. Cache file exists
        2. Cache is fresh (< 30 days old)
        3. Cache is not being bypassed (refresh flag)
        
        Automatically invalidates cache entries older than 90 days.
        
        Args:
            business_id: Unique business identifier
            bypass_cache: If True, ignore cache and return None
            
        Returns:
            List of cached AgeSignals if available and fresh, None otherwise
        """
        if bypass_cache:
            logger.debug(f"Cache bypass requested for business {business_id}")
            return None
        
        cache_file = self._get_cache_file_path(business_id)
        
        if not cache_file.exists():
            logger.debug(f"No cache file found for business {business_id}")
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Parse the cache timestamp
            cache_timestamp_str = cache_data.get('timestamp')
            if not cache_timestamp_str:
                logger.warning(f"Cache file missing timestamp for business {business_id}")
                return None
            
            cache_timestamp = datetime.fromisoformat(cache_timestamp_str)
            now = datetime.now()
            age_days = (now - cache_timestamp).days
            
            # Auto-invalidate cache older than 90 days
            if age_days >= config.cache.cacheInvalidationAge:
                logger.info(
                    f"Cache for business {business_id} is {age_days} days old "
                    f"(>= {config.cache.cacheInvalidationAge} days), auto-invalidating"
                )
                self.invalidateCache(business_id)
                return None
            
            # Check if cache is fresh (< 30 days)
            if age_days >= config.cache.cacheDuration:
                logger.debug(
                    f"Cache for business {business_id} is {age_days} days old "
                    f"(> {config.cache.cacheDuration} days), considered stale"
                )
                return None
            
            # Parse and return the cached signals
            signals_data = cache_data.get('signals', [])
            signals = []
            
            for signal_dict in signals_data:
                try:
                    # Convert date strings back to datetime objects
                    signal_dict['date'] = datetime.fromisoformat(signal_dict['date'])
                    signal_dict['collectedAt'] = datetime.fromisoformat(signal_dict['collectedAt'])
                    
                    # Convert source string to DataSource enum
                    signal_dict['source'] = DataSource(signal_dict['source'])
                    
                    signal = AgeSignal(**signal_dict)
                    signals.append(signal)
                except Exception as e:
                    logger.warning(f"Failed to parse cached signal: {e}")
                    continue
            
            if signals:
                logger.info(
                    f"Retrieved {len(signals)} cached signals for business {business_id} "
                    f"(cache age: {age_days} days)"
                )
                return signals
            else:
                logger.warning(f"Cache file exists but no valid signals found for business {business_id}")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse cache file for business {business_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error reading cache for business {business_id}: {e}")
            return None
    
    def storeCachedSignals(
        self,
        business_id: str,
        signals: List[AgeSignal],
        timestamp: Optional[datetime] = None
    ) -> None:
        """
        Store age signals in cache with timestamp.
        
        Args:
            business_id: Unique business identifier
            signals: List of age signals to cache
            timestamp: Collection timestamp (defaults to now)
        """
        if not signals:
            logger.debug(f"No signals to cache for business {business_id}")
            return
        
        cache_file = self._get_cache_file_path(business_id)
        timestamp = timestamp or datetime.now()
        
        try:
            # Convert signals to serializable format
            signals_data = []
            for signal in signals:
                signal_dict = {
                    'source': signal.source.value,
                    'date': signal.date.isoformat(),
                    'confidenceWeight': signal.confidenceWeight,
                    'collectedAt': signal.collectedAt.isoformat(),
                    'metadata': signal.metadata
                }
                signals_data.append(signal_dict)
            
            cache_data = {
                'business_id': business_id,
                'timestamp': timestamp.isoformat(),
                'signals': signals_data
            }
            
            # Write to cache file
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Cached {len(signals)} signals for business {business_id}")
            
        except Exception as e:
            logger.error(f"Failed to store cache for business {business_id}: {e}")
    
    def invalidateCache(self, business_id: str) -> None:
        """
        Remove cached data for a business.
        
        Args:
            business_id: Unique business identifier
        """
        cache_file = self._get_cache_file_path(business_id)
        
        if cache_file.exists():
            try:
                cache_file.unlink()
                logger.info(f"Invalidated cache for business {business_id}")
            except Exception as e:
                logger.error(f"Failed to invalidate cache for business {business_id}: {e}")
        else:
            logger.debug(f"No cache file to invalidate for business {business_id}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the cache.
        
        Returns:
            Dictionary with cache statistics including total entries,
            fresh entries, stale entries, and old entries.
        """
        stats = {
            'total_entries': 0,
            'fresh_entries': 0,  # < 30 days
            'stale_entries': 0,  # 30-90 days
            'old_entries': 0,    # > 90 days
            'invalid_entries': 0
        }
        
        if not self.cache_directory.exists():
            return stats
        
        now = datetime.now()
        
        for cache_file in self.cache_directory.glob('*.json'):
            stats['total_entries'] += 1
            
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                timestamp_str = cache_data.get('timestamp')
                if timestamp_str:
                    timestamp = datetime.fromisoformat(timestamp_str)
                    age_days = (now - timestamp).days
                    
                    if age_days < config.cache.cacheDuration:
                        stats['fresh_entries'] += 1
                    elif age_days < config.cache.cacheInvalidationAge:
                        stats['stale_entries'] += 1
                    else:
                        stats['old_entries'] += 1
                else:
                    stats['invalid_entries'] += 1
                    
            except Exception:
                stats['invalid_entries'] += 1
        
        return stats
    
    def clear_old_cache(self) -> int:
        """
        Clear all cache entries older than 90 days.
        
        Returns:
            Number of cache entries cleared
        """
        cleared_count = 0
        
        if not self.cache_directory.exists():
            return cleared_count
        
        now = datetime.now()
        
        for cache_file in self.cache_directory.glob('*.json'):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                timestamp_str = cache_data.get('timestamp')
                if timestamp_str:
                    timestamp = datetime.fromisoformat(timestamp_str)
                    age_days = (now - timestamp).days
                    
                    if age_days >= config.cache.cacheInvalidationAge:
                        cache_file.unlink()
                        cleared_count += 1
                        logger.debug(f"Cleared old cache file: {cache_file.name}")
                        
            except Exception as e:
                logger.warning(f"Error processing cache file {cache_file.name}: {e}")
        
        if cleared_count > 0:
            logger.info(f"Cleared {cleared_count} old cache entries")
        
        return cleared_count
