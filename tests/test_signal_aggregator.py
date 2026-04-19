"""
Tests for SignalAggregator class.

This module tests the aggregation of age signals, including weighted
average calculation and conflict detection.
"""

import pytest
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

from src.signal_aggregator import SignalAggregator, AggregatedResult
from src.models import AgeSignal, DataSource, Conflict
from src.config import Config


@pytest.fixture
def aggregator():
    """Create aggregator instance for testing."""
    return SignalAggregator()


@pytest.fixture
def sample_signals():
    """Create sample age signals for testing."""
    return [
        AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 15),
            confidenceWeight=1.0
        ),
        AgeSignal(
            source=DataSource.WHOIS,
            date=datetime(2023, 2, 1),
            confidenceWeight=0.8
        ),
        AgeSignal(
            source=DataSource.GOOGLE_REVIEWS,
            date=datetime(2023, 3, 10),
            confidenceWeight=0.6
        ),
    ]


class TestAggregatedResult:
    """Tests for AggregatedResult class."""
    
    def test_initialization(self):
        """Test AggregatedResult initialization."""
        result = AggregatedResult()
        
        assert result.weighted_average_date is None
        assert result.signals == []
        assert result.conflicts == []
        assert result.has_conflicts is False
        assert result.total_weight == 0.0
    
    def test_set_weighted_average(self):
        """Test setting weighted average date."""
        result = AggregatedResult()
        date = datetime(2023, 1, 15)
        
        result.set_weighted_average(date, 2.4)
        
        assert result.weighted_average_date == date
        assert result.total_weight == 2.4
    
    def test_add_conflict(self):
        """Test adding conflicts."""
        result = AggregatedResult()
        
        signal1 = AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 1),
            confidenceWeight=1.0
        )
        signal2 = AgeSignal(
            source=DataSource.WHOIS,
            date=datetime(2024, 6, 1),
            confidenceWeight=0.8
        )
        
        conflict = Conflict(
            signal1=signal1,
            signal2=signal2,
            monthsDifference=17.0
        )
        
        result.add_conflict(conflict)
        
        assert len(result.conflicts) == 1
        assert result.has_conflicts is True
        assert result.conflicts[0] == conflict


class TestSignalAggregator:
    """Tests for SignalAggregator class."""
    
    def test_initialization(self, aggregator):
        """Test aggregator initialization."""
        assert aggregator.config is not None
    
    def test_aggregate_empty_signals(self, aggregator):
        """Test aggregating empty signal list."""
        result = aggregator.aggregate_signals([])
        
        assert result.weighted_average_date is None
        assert result.signals == []
        assert result.conflicts == []
        assert result.has_conflicts is False
    
    def test_aggregate_single_signal(self, aggregator):
        """Test aggregating single signal."""
        signal = AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 15),
            confidenceWeight=1.0
        )
        
        result = aggregator.aggregate_signals([signal])
        
        assert result.weighted_average_date == datetime(2023, 1, 15)
        assert len(result.signals) == 1
        assert len(result.conflicts) == 0
        assert result.has_conflicts is False
    
    def test_aggregate_multiple_signals_no_conflicts(self, aggregator, sample_signals):
        """Test aggregating multiple signals without conflicts."""
        result = aggregator.aggregate_signals(sample_signals)
        
        assert result.weighted_average_date is not None
        assert len(result.signals) == 3
        assert len(result.conflicts) == 0
        assert result.has_conflicts is False
        assert result.total_weight == 2.4  # 1.0 + 0.8 + 0.6
    
    def test_aggregate_signals_with_conflicts(self, aggregator):
        """Test aggregating signals with conflicts (> 12 months apart)."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2024, 6, 1),  # 17 months later
                confidenceWeight=0.8
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        assert result.weighted_average_date is not None
        assert len(result.signals) == 2
        assert len(result.conflicts) == 1
        assert result.has_conflicts is True
        assert result.conflicts[0].monthsDifference > 12


class TestWeightedAverageCalculation:
    """Tests for weighted average calculation."""
    
    def test_weighted_average_equal_weights(self, aggregator):
        """Test weighted average with equal weights."""
        signals = [
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2023, 1, 1),
                confidenceWeight=0.5
            ),
            AgeSignal(
                source=DataSource.PHOTOS,
                date=datetime(2023, 3, 1),
                confidenceWeight=0.5
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        # With equal weights, average should be midpoint
        # Jan 1 to Mar 1 = 59 days, midpoint = ~Feb 1
        assert result.weighted_average_date is not None
        # Allow some tolerance for date calculation
        expected = datetime(2023, 2, 1)
        diff = abs((result.weighted_average_date - expected).days)
        assert diff <= 2  # Within 2 days
    
    def test_weighted_average_different_weights(self, aggregator):
        """Test weighted average with different weights."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0  # High weight
            ),
            AgeSignal(
                source=DataSource.PHOTOS,
                date=datetime(2023, 12, 1),
                confidenceWeight=0.1  # Low weight
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        # With high weight on Jan 1, average should be closer to Jan 1
        assert result.weighted_average_date is not None
        # Should be much closer to Jan 1 than Dec 1
        days_from_jan = (result.weighted_average_date - datetime(2023, 1, 1)).days
        days_from_dec = (datetime(2023, 12, 1) - result.weighted_average_date).days
        assert days_from_jan < days_from_dec
    
    def test_weighted_average_zero_total_weight(self, aggregator):
        """Test weighted average with zero total weight."""
        signals = [
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2023, 1, 1),
                confidenceWeight=0.0
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        # Should handle gracefully
        assert result.weighted_average_date is None


class TestConflictDetection:
    """Tests for conflict detection."""
    
    def test_detect_conflicts_no_signals(self, aggregator):
        """Test conflict detection with no signals."""
        conflicts = aggregator.detect_conflicts([])
        
        assert len(conflicts) == 0
    
    def test_detect_conflicts_single_signal(self, aggregator):
        """Test conflict detection with single signal."""
        signal = AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 1),
            confidenceWeight=1.0
        )
        
        conflicts = aggregator.detect_conflicts([signal])
        
        assert len(conflicts) == 0
    
    def test_detect_conflicts_signals_within_threshold(self, aggregator):
        """Test conflict detection with signals within threshold (< 12 months)."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 6, 1),  # 5 months later
                confidenceWeight=0.8
            ),
        ]
        
        conflicts = aggregator.detect_conflicts(signals)
        
        assert len(conflicts) == 0
    
    def test_detect_conflicts_signals_exceed_threshold(self, aggregator):
        """Test conflict detection with signals exceeding threshold (> 12 months)."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2024, 6, 1),  # 17 months later
                confidenceWeight=0.8
            ),
        ]
        
        conflicts = aggregator.detect_conflicts(signals)
        
        assert len(conflicts) == 1
        assert conflicts[0].signal1.source == DataSource.GOVERNMENT
        assert conflicts[0].signal2.source == DataSource.WHOIS
        assert conflicts[0].monthsDifference > 12
    
    def test_detect_conflicts_multiple_pairs(self, aggregator):
        """Test conflict detection with multiple conflicting pairs."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2024, 6, 1),  # 17 months later
                confidenceWeight=0.8
            ),
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2025, 1, 1),  # 24 months from first, 7 months from second
                confidenceWeight=0.6
            ),
        ]
        
        conflicts = aggregator.detect_conflicts(signals)
        
        # Should detect 2 conflicts: (1,2) and (1,3)
        # (2,3) is only 7 months apart, so not a conflict
        assert len(conflicts) == 2
    
    def test_detect_conflicts_exactly_at_threshold(self, aggregator):
        """Test conflict detection at exactly 12 months."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2024, 1, 1),  # Exactly 12 months
                confidenceWeight=0.8
            ),
        ]
        
        conflicts = aggregator.detect_conflicts(signals)
        
        # At exactly 12 months, should not be a conflict (threshold is >12)
        assert len(conflicts) == 0


class TestUtilityMethods:
    """Tests for utility methods."""
    
    def test_get_earliest_signal(self, aggregator, sample_signals):
        """Test getting earliest signal."""
        earliest = aggregator.get_earliest_signal(sample_signals)
        
        assert earliest is not None
        assert earliest.source == DataSource.GOVERNMENT
        assert earliest.date == datetime(2023, 1, 15)
    
    def test_get_earliest_signal_empty(self, aggregator):
        """Test getting earliest signal from empty list."""
        earliest = aggregator.get_earliest_signal([])
        
        assert earliest is None
    
    def test_get_latest_signal(self, aggregator, sample_signals):
        """Test getting latest signal."""
        latest = aggregator.get_latest_signal(sample_signals)
        
        assert latest is not None
        assert latest.source == DataSource.GOOGLE_REVIEWS
        assert latest.date == datetime(2023, 3, 10)
    
    def test_get_latest_signal_empty(self, aggregator):
        """Test getting latest signal from empty list."""
        latest = aggregator.get_latest_signal([])
        
        assert latest is None
    
    def test_get_signals_by_source(self, aggregator, sample_signals):
        """Test filtering signals by source."""
        whois_signals = aggregator.get_signals_by_source(
            sample_signals,
            DataSource.WHOIS
        )
        
        assert len(whois_signals) == 1
        assert whois_signals[0].source == DataSource.WHOIS
    
    def test_get_signals_by_source_not_found(self, aggregator, sample_signals):
        """Test filtering signals by source that doesn't exist."""
        yelp_signals = aggregator.get_signals_by_source(
            sample_signals,
            DataSource.YELP
        )
        
        assert len(yelp_signals) == 0
    
    def test_get_date_range(self, aggregator, sample_signals):
        """Test getting date range."""
        earliest, latest = aggregator.get_date_range(sample_signals)
        
        assert earliest == datetime(2023, 1, 15)
        assert latest == datetime(2023, 3, 10)
    
    def test_get_date_range_empty(self, aggregator):
        """Test getting date range from empty list."""
        earliest, latest = aggregator.get_date_range([])
        
        assert earliest is None
        assert latest is None
    
    def test_calculate_months_difference(self, aggregator):
        """Test calculating months difference."""
        date1 = datetime(2023, 6, 1)
        date2 = datetime(2023, 1, 1)
        
        diff = aggregator._calculate_months_difference(date1, date2)
        
        # Should be approximately 5 months
        assert 4.5 <= diff <= 5.5
    
    def test_calculate_months_difference_negative(self, aggregator):
        """Test calculating months difference (negative)."""
        date1 = datetime(2023, 1, 1)
        date2 = datetime(2023, 6, 1)
        
        diff = aggregator._calculate_months_difference(date1, date2)
        
        # Should be approximately -5 months
        assert -5.5 <= diff <= -4.5
    
    def test_calculate_months_difference_years(self, aggregator):
        """Test calculating months difference across years."""
        date1 = datetime(2024, 1, 1)
        date2 = datetime(2023, 1, 1)
        
        diff = aggregator._calculate_months_difference(date1, date2)
        
        # Should be approximately 12 months
        assert 11.5 <= diff <= 12.5


class TestEdgeCases:
    """Tests for edge cases."""
    
    def test_aggregate_signals_same_date(self, aggregator):
        """Test aggregating signals with same date."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 1, 1),
                confidenceWeight=0.8
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        assert result.weighted_average_date == datetime(2023, 1, 1)
        assert len(result.conflicts) == 0
    
    def test_aggregate_signals_very_old_dates(self, aggregator):
        """Test aggregating signals with very old dates."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(1990, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(1990, 6, 1),
                confidenceWeight=0.8
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        assert result.weighted_average_date is not None
        assert result.weighted_average_date.year == 1990
    
    def test_aggregate_signals_future_dates(self, aggregator):
        """Test aggregating signals with future dates."""
        future_date = datetime.now() + timedelta(days=365)
        
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=future_date,
                confidenceWeight=1.0
            ),
        ]
        
        result = aggregator.aggregate_signals(signals)
        
        # Should handle future dates without error
        assert result.weighted_average_date is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
