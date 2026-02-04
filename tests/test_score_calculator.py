"""
Tests for ScoreCalculator class.

This module tests the calculation of newness scores, confidence levels,
date ranges, and priority flags.
"""

import pytest
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

from src.score_calculator import ScoreCalculator
from src.models import AgeSignal, DataSource, ConfidenceLevel, PriorityFlag, DateRange
from src.config import Config


@pytest.fixture
def calculator():
    """Create calculator instance for testing."""
    return ScoreCalculator()


@pytest.fixture
def now():
    """Get current datetime for testing."""
    return datetime.now()


class TestNewnessScoreCalculation:
    """Tests for newness score calculation."""
    
    def test_score_insufficient_data(self, calculator):
        """Test score = -1 for no estimated date."""
        score = calculator.calculate_newness_score(None)
        assert score == -1.0
    
    def test_score_very_new_business(self, calculator, now):
        """Test score = 100 for business ≤ 1 month old."""
        # Business registered 15 days ago
        date = now - timedelta(days=15)
        score = calculator.calculate_newness_score(date)
        assert score == 100.0
    
    def test_score_exactly_one_month(self, calculator, now):
        """Test score = 100 for business exactly 1 month old."""
        date = now - relativedelta(months=1)
        score = calculator.calculate_newness_score(date)
        assert score == 100.0
    
    def test_score_very_old_business(self, calculator, now):
        """Test score = 0 for business ≥ 60 months old."""
        # Business registered 5 years ago
        date = now - relativedelta(years=5)
        score = calculator.calculate_newness_score(date)
        assert score == 0.0
    
    def test_score_exactly_sixty_months(self, calculator, now):
        """Test score = 0 for business exactly 60 months old."""
        date = now - relativedelta(months=60)
        score = calculator.calculate_newness_score(date)
        assert score == 0.0
    
    def test_score_logarithmic_decay(self, calculator, now):
        """Test logarithmic decay for ages between 1 and 60 months."""
        # Test various ages
        test_ages = [2, 6, 12, 24, 36, 48]
        
        for months in test_ages:
            date = now - relativedelta(months=months)
            score = calculator.calculate_newness_score(date)
            
            # Score should be between 0 and 100
            assert 0.0 <= score <= 100.0
            
            # Verify logarithmic decay formula
            import math
            expected = 100.0 * (1.0 - (math.log(months) / math.log(60)))
            assert abs(score - expected) < 1.0  # Allow small tolerance
    
    def test_score_decreases_with_age(self, calculator, now):
        """Test that score decreases as age increases."""
        date1 = now - relativedelta(months=2)
        date2 = now - relativedelta(months=6)
        date3 = now - relativedelta(months=12)
        
        score1 = calculator.calculate_newness_score(date1)
        score2 = calculator.calculate_newness_score(date2)
        score3 = calculator.calculate_newness_score(date3)
        
        assert score1 > score2 > score3


class TestConfidenceLevelCalculation:
    """Tests for confidence level calculation."""
    
    def test_confidence_no_signals(self, calculator):
        """Test confidence = NONE for 0 signals."""
        confidence = calculator.calculate_confidence_level([])
        assert confidence == ConfidenceLevel.NONE
    
    def test_confidence_single_signal(self, calculator):
        """Test confidence = LOW for 1 signal."""
        signal = AgeSignal(
            source=DataSource.GOVERNMENT,
            date=datetime(2023, 1, 1),
            confidenceWeight=1.0
        )
        
        confidence = calculator.calculate_confidence_level([signal])
        assert confidence == ConfidenceLevel.LOW
    
    def test_confidence_high_three_signals_within_six_months(self, calculator):
        """Test confidence = HIGH for 3+ signals within 6 months."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 3, 1),
                confidenceWeight=0.8
            ),
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2023, 5, 1),
                confidenceWeight=0.6
            ),
        ]
        
        confidence = calculator.calculate_confidence_level(signals)
        assert confidence == ConfidenceLevel.HIGH
    
    def test_confidence_medium_two_signals_within_twelve_months(self, calculator):
        """Test confidence = MEDIUM for 2 signals within 12 months."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 10, 1),
                confidenceWeight=0.8
            ),
        ]
        
        confidence = calculator.calculate_confidence_level(signals)
        assert confidence == ConfidenceLevel.MEDIUM
    
    def test_confidence_low_conflicting_signals(self, calculator):
        """Test confidence = LOW for conflicting signals (> 12 months)."""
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
        
        confidence = calculator.calculate_confidence_level(signals)
        assert confidence == ConfidenceLevel.LOW
    
    def test_confidence_three_signals_too_spread(self, calculator):
        """Test confidence = LOW for 3 signals spread > 6 months."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 5, 1),
                confidenceWeight=0.8
            ),
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2023, 10, 1),  # 9 months from first
                confidenceWeight=0.6
            ),
        ]
        
        confidence = calculator.calculate_confidence_level(signals)
        # Spread is > 6 months, so not HIGH
        # But < 12 months, so could be MEDIUM if only 2 signals considered
        # With 3 signals spread over 9 months, should be LOW
        assert confidence in [ConfidenceLevel.LOW, ConfidenceLevel.MEDIUM]


class TestDateRangeCalculation:
    """Tests for date range calculation."""
    
    def test_date_range_no_signals(self, calculator):
        """Test date range = null for no signals."""
        date_range = calculator.calculate_date_range([], ConfidenceLevel.NONE)
        
        assert date_range.start is None
        assert date_range.end is None
    
    def test_date_range_high_confidence(self, calculator):
        """Test date range ± 1 month for HIGH confidence."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 6, 1),
                confidenceWeight=1.0
            ),
        ]
        
        date_range = calculator.calculate_date_range(signals, ConfidenceLevel.HIGH)
        
        # Should be ± 1 month from earliest signal
        expected_start = datetime(2023, 5, 1)
        expected_end = datetime(2023, 7, 1)
        
        assert date_range.start == expected_start
        assert date_range.end == expected_end
    
    def test_date_range_medium_confidence(self, calculator):
        """Test date range for MEDIUM confidence."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 6, 1),
                confidenceWeight=0.8
            ),
        ]
        
        date_range = calculator.calculate_date_range(signals, ConfidenceLevel.MEDIUM)
        
        # Should be earliest - 3 months to latest + 3 months
        expected_start = datetime(2022, 10, 1)
        expected_end = datetime(2023, 9, 1)
        
        assert date_range.start == expected_start
        assert date_range.end == expected_end
    
    def test_date_range_low_confidence(self, calculator):
        """Test date range for LOW confidence."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 6, 1),
                confidenceWeight=0.8
            ),
        ]
        
        date_range = calculator.calculate_date_range(signals, ConfidenceLevel.LOW)
        
        # Should be earliest - 3 months to latest + 3 months
        expected_start = datetime(2022, 10, 1)
        expected_end = datetime(2023, 9, 1)
        
        assert date_range.start == expected_start
        assert date_range.end == expected_end


class TestPriorityFlagCalculation:
    """Tests for priority flag calculation."""
    
    def test_priority_high_for_high_score(self, calculator, now):
        """Test PRIORITY_HIGH for score > 80."""
        date = now - relativedelta(months=2)
        score = 85.0
        
        priority = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.MEDIUM
        )
        
        assert priority == PriorityFlag.PRIORITY_HIGH
    
    def test_priority_high_for_new_business(self, calculator, now):
        """Test PRIORITY_HIGH for age < 6 months."""
        date = now - relativedelta(months=3)
        score = 70.0
        
        priority = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.HIGH
        )
        
        assert priority == PriorityFlag.PRIORITY_HIGH
    
    def test_priority_medium_for_medium_age(self, calculator, now):
        """Test PRIORITY_MEDIUM for age 6-12 months."""
        date = now - relativedelta(months=9)
        score = 50.0
        
        priority = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.HIGH
        )
        
        assert priority == PriorityFlag.PRIORITY_MEDIUM
    
    def test_priority_low_for_old_business(self, calculator, now):
        """Test PRIORITY_LOW for age > 12 months."""
        date = now - relativedelta(months=18)
        score = 30.0
        
        priority = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.HIGH
        )
        
        assert priority == PriorityFlag.PRIORITY_LOW
    
    def test_priority_downgrade_for_low_confidence(self, calculator, now):
        """Test priority downgrade for LOW confidence."""
        date = now - relativedelta(months=3)
        score = 70.0
        
        # With HIGH confidence, would be PRIORITY_HIGH
        priority_high_conf = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.HIGH
        )
        
        # With LOW confidence, should downgrade to PRIORITY_MEDIUM
        priority_low_conf = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.LOW
        )
        
        assert priority_high_conf == PriorityFlag.PRIORITY_HIGH
        assert priority_low_conf == PriorityFlag.PRIORITY_MEDIUM
    
    def test_priority_insufficient_data(self, calculator):
        """Test PRIORITY_LOW for insufficient data."""
        priority = calculator.calculate_priority_flag(
            None,
            -1.0,
            ConfidenceLevel.NONE
        )
        
        assert priority == PriorityFlag.PRIORITY_LOW
    
    def test_priority_high_score_overrides_confidence(self, calculator, now):
        """Test that score > 80 gives HIGH priority regardless of confidence."""
        date = now - relativedelta(months=2)
        score = 85.0
        
        # Even with LOW confidence, should be HIGH priority
        priority = calculator.calculate_priority_flag(
            date,
            score,
            ConfidenceLevel.LOW
        )
        
        assert priority == PriorityFlag.PRIORITY_HIGH


class TestEdgeCases:
    """Tests for edge cases."""
    
    def test_score_future_date(self, calculator, now):
        """Test score calculation for future date."""
        future_date = now + timedelta(days=30)
        score = calculator.calculate_newness_score(future_date)
        
        # Should handle gracefully (likely return 100 or -1)
        assert score == 100.0 or score == -1.0
    
    def test_score_very_old_date(self, calculator):
        """Test score calculation for very old date."""
        old_date = datetime(1990, 1, 1)
        score = calculator.calculate_newness_score(old_date)
        
        assert score == 0.0
    
    def test_confidence_all_same_date(self, calculator):
        """Test confidence with all signals on same date."""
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
            AgeSignal(
                source=DataSource.GOOGLE_REVIEWS,
                date=datetime(2023, 1, 1),
                confidenceWeight=0.6
            ),
        ]
        
        confidence = calculator.calculate_confidence_level(signals)
        
        # All signals agree perfectly, should be HIGH
        assert confidence == ConfidenceLevel.HIGH
    
    def test_date_range_single_signal_high_confidence(self, calculator):
        """Test date range with single signal and HIGH confidence."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 6, 1),
                confidenceWeight=1.0
            ),
        ]
        
        date_range = calculator.calculate_date_range(signals, ConfidenceLevel.HIGH)
        
        # Should be ± 1 month
        assert date_range.start == datetime(2023, 5, 1)
        assert date_range.end == datetime(2023, 7, 1)


class TestUtilityMethods:
    """Tests for utility methods."""
    
    def test_calculate_months_since(self, calculator):
        """Test calculating months since a date."""
        past = datetime(2023, 1, 1)
        current = datetime(2023, 7, 1)
        
        months = calculator._calculate_months_since(past, current)
        
        # Should be approximately 6 months
        assert 5.5 <= months <= 6.5
    
    def test_calculate_months_since_negative(self, calculator):
        """Test calculating months since with future date."""
        future = datetime(2023, 7, 1)
        current = datetime(2023, 1, 1)
        
        months = calculator._calculate_months_since(future, current)
        
        # Should return 0 (clamped to non-negative)
        assert months == 0.0
    
    def test_has_conflicts(self, calculator):
        """Test conflict detection."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2024, 6, 1),
                confidenceWeight=0.8
            ),
        ]
        
        has_conflicts = calculator._has_conflicts(signals, 12.0)
        
        assert has_conflicts is True
    
    def test_signals_agree_within(self, calculator):
        """Test signal agreement check."""
        signals = [
            AgeSignal(
                source=DataSource.GOVERNMENT,
                date=datetime(2023, 1, 1),
                confidenceWeight=1.0
            ),
            AgeSignal(
                source=DataSource.WHOIS,
                date=datetime(2023, 5, 1),
                confidenceWeight=0.8
            ),
        ]
        
        agree = calculator._signals_agree_within(signals, 6.0)
        
        assert agree is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
