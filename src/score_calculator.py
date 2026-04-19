"""
Score calculator for computing newness scores, confidence levels, and date ranges.

This module implements the ScoreCalculator class that calculates:
- Newness scores (0-100) using logarithmic decay
- Confidence levels based on signal agreement
- Registration date ranges based on signals and confidence
- Priority flags for lead targeting
"""

import math
from datetime import datetime
from typing import List, Optional
from dateutil.relativedelta import relativedelta

from src.models import (
    AgeSignal,
    ConfidenceLevel,
    DateRange,
    PriorityFlag
)
from src.config import Config, config as default_config
from src.logging_config import LoggerMixin


class ScoreCalculator(LoggerMixin):
    """
    Calculator for newness scores, confidence levels, and date ranges.
    
    This class implements the scoring logic for business age detection:
    - Newness score: 0-100 scale with logarithmic decay
    - Confidence level: Based on number and agreement of signals
    - Date range: Estimated registration date range
    - Priority flag: High/Medium/Low based on age and score
    
    Implements Requirements:
    - 4.2, 4.3, 4.4, 4.5: Newness score calculation
    - 5.1, 5.2, 5.3, 5.4, 5.5: Confidence level assessment
    - 6.1, 6.2, 6.3, 6.4, 6.5: Date range estimation
    - 8.1, 8.2, 8.3, 8.4, 8.5: Priority flag assignment
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize score calculator.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        self.config = config or default_config
    
    def calculate_newness_score(self, estimated_date: Optional[datetime]) -> float:
        """
        Calculate newness score (0-100) based on estimated registration date.
        
        The score uses logarithmic decay:
        - Score = 100 for age ≤ 1 month
        - Score = 0 for age ≥ 60 months
        - Score = 100 * (1 - log(age_months) / log(60)) for ages in between
        - Score = -1 for no estimated date (insufficient data)
        
        Implements Requirements:
        - 4.2: Score = 100 for businesses ≤ 1 month old
        - 4.3: Score = 0 for businesses ≥ 5 years old
        - 4.4: Logarithmic decay function
        - 4.5: Score = -1 for insufficient data
        
        Args:
            estimated_date: Estimated registration date.
        
        Returns:
            Newness score (0-100, or -1 for insufficient data).
        """
        # Handle no estimated date (insufficient data)
        if estimated_date is None:
            self.logger.debug("No estimated date, returning score -1")
            return -1.0
        
        # Calculate age in months
        now = datetime.now()
        age_months = self._calculate_months_since(estimated_date, now)
        
        self.logger.debug(f"Estimated date: {estimated_date.isoformat()}, Age: {age_months:.1f} months")
        
        # Get thresholds from config
        new_threshold = self.config.scoring.newBusinessMonths
        old_threshold = self.config.scoring.oldBusinessMonths
        
        # Score = 100 for age ≤ 1 month
        if age_months <= new_threshold:
            score = 100.0
            self.logger.info(f"Business age ≤ {new_threshold} month(s), score = 100")
            return score
        
        # Score = 0 for age ≥ 60 months
        if age_months >= old_threshold:
            score = 0.0
            self.logger.info(f"Business age ≥ {old_threshold} months, score = 0")
            return score
        
        # Logarithmic decay for ages in between
        # Formula: score = 100 * (1 - log(age_months) / log(60))
        try:
            log_age = math.log(age_months)
            log_threshold = math.log(old_threshold)
            score = 100.0 * (1.0 - (log_age / log_threshold))
            
            # Ensure score is within bounds
            score = max(0.0, min(100.0, score))
            
            self.logger.info(f"Calculated newness score: {score:.2f} for age {age_months:.1f} months")
            
            return score
            
        except (ValueError, ZeroDivisionError) as e:
            self.logger.error(f"Error calculating newness score: {str(e)}")
            return -1.0
    
    def calculate_confidence_level(self, signals: List[AgeSignal]) -> ConfidenceLevel:
        """
        Calculate confidence level based on signal agreement.
        
        Confidence levels:
        - HIGH: 3+ signals agreeing within 6 months
        - MEDIUM: 2 signals agreeing within 12 months
        - LOW: 1 signal OR conflicting signals
        - NONE: 0 signals
        
        Implements Requirements:
        - 5.1: HIGH for 3+ signals within 6 months
        - 5.2: MEDIUM for 2 signals within 12 months
        - 5.3: LOW for 1 signal
        - 5.4: LOW for conflicting signals (> 12 months)
        - 5.5: NONE for 0 signals
        
        Args:
            signals: List of age signals.
        
        Returns:
            ConfidenceLevel enum value.
        """
        # NONE: 0 signals
        if not signals:
            self.logger.debug("No signals, confidence = NONE")
            return ConfidenceLevel.NONE
        
        # LOW: 1 signal
        if len(signals) == 1:
            self.logger.debug("Single signal, confidence = LOW")
            return ConfidenceLevel.LOW
        
        # Get thresholds from config
        high_conf_signals = self.config.scoring.highConfidenceSignals
        high_conf_months = self.config.scoring.highConfidenceAgreementMonths
        medium_conf_signals = self.config.scoring.mediumConfidenceSignals
        medium_conf_months = self.config.scoring.mediumConfidenceAgreementMonths
        conflict_threshold = self.config.scoring.conflictThresholdMonths
        
        # Check for conflicts (signals > 12 months apart)
        has_conflicts = self._has_conflicts(signals, conflict_threshold)
        
        if has_conflicts:
            self.logger.debug("Signals have conflicts (> 12 months), confidence = LOW")
            return ConfidenceLevel.LOW
        
        # HIGH: 3+ signals agreeing within 6 months
        if len(signals) >= high_conf_signals:
            if self._signals_agree_within(signals, high_conf_months):
                self.logger.info(
                    f"{len(signals)} signals agree within {high_conf_months} months, "
                    f"confidence = HIGH"
                )
                return ConfidenceLevel.HIGH
        
        # MEDIUM: 2+ signals agreeing within 12 months
        if len(signals) >= medium_conf_signals:
            if self._signals_agree_within(signals, medium_conf_months):
                self.logger.info(
                    f"{len(signals)} signals agree within {medium_conf_months} months, "
                    f"confidence = MEDIUM"
                )
                return ConfidenceLevel.MEDIUM
        
        # Default to LOW if criteria not met
        self.logger.debug("Signals don't meet HIGH or MEDIUM criteria, confidence = LOW")
        return ConfidenceLevel.LOW
    
    def calculate_date_range(
        self,
        signals: List[AgeSignal],
        confidence: ConfidenceLevel
    ) -> DateRange:
        """
        Calculate estimated registration date range.
        
        Date range calculation:
        - HIGH confidence: earliest_signal ± 1 month
        - MEDIUM/LOW confidence: earliest_signal - 3 months to latest_signal + 3 months
        - NONE: null range
        
        Implements Requirements:
        - 6.1: Calculate earliest and latest plausible dates
        - 6.2: Start = earliest signal - 3 months
        - 6.3: End = latest signal + 3 months
        - 6.4: Narrow to ± 1 month for HIGH confidence
        - 6.5: null for no signals
        
        Args:
            signals: List of age signals.
            confidence: Confidence level.
        
        Returns:
            DateRange with start and end dates.
        """
        # NONE: null range
        if not signals or confidence == ConfidenceLevel.NONE:
            self.logger.debug("No signals or NONE confidence, returning null range")
            return DateRange(start=None, end=None)
        
        # Get earliest and latest signals
        earliest_date = min(s.date for s in signals)
        latest_date = max(s.date for s in signals)
        
        # Get margin from config
        high_margin = self.config.scoring.highConfidenceDateRangeMonths
        low_margin = self.config.scoring.lowConfidenceDateRangeMonths
        
        # HIGH confidence: ± 1 month from earliest
        if confidence == ConfidenceLevel.HIGH:
            start = earliest_date - relativedelta(months=high_margin)
            end = earliest_date + relativedelta(months=high_margin)
            
            self.logger.info(
                f"HIGH confidence date range: {start.isoformat()} to {end.isoformat()}"
            )
        
        # MEDIUM/LOW confidence: earliest - 3 months to latest + 3 months
        else:
            start = earliest_date - relativedelta(months=low_margin)
            end = latest_date + relativedelta(months=low_margin)
            
            self.logger.info(
                f"{confidence.value} confidence date range: "
                f"{start.isoformat()} to {end.isoformat()}"
            )
        
        return DateRange(start=start, end=end)
    
    def calculate_priority_flag(
        self,
        estimated_date: Optional[datetime],
        newness_score: float,
        confidence: ConfidenceLevel
    ) -> PriorityFlag:
        """
        Calculate priority flag for lead targeting.
        
        Priority assignment:
        - PRIORITY_HIGH: age < 6 months OR score > 80
        - PRIORITY_MEDIUM: age 6-12 months
        - PRIORITY_LOW: age > 12 months
        - Downgrade by one level if confidence is LOW
        
        Implements Requirements:
        - 8.1: HIGH for age < 6 months
        - 8.2: MEDIUM for age 6-12 months
        - 8.3: LOW for age > 12 months
        - 8.4: Downgrade if confidence is LOW
        - 8.5: HIGH for score > 80 regardless of confidence
        
        Args:
            estimated_date: Estimated registration date.
            newness_score: Calculated newness score.
            confidence: Confidence level.
        
        Returns:
            PriorityFlag enum value.
        """
        # Get thresholds from config
        high_priority_months = self.config.priority.highPriorityMonths
        medium_priority_months = self.config.priority.mediumPriorityMonths
        high_score_threshold = self.config.priority.highPriorityScoreThreshold
        
        # HIGH priority for score > 80 (regardless of confidence)
        if newness_score > high_score_threshold:
            self.logger.info(
                f"Score {newness_score:.1f} > {high_score_threshold}, "
                f"priority = HIGH"
            )
            return PriorityFlag.PRIORITY_HIGH
        
        # Handle insufficient data
        if estimated_date is None or newness_score == -1:
            self.logger.debug("Insufficient data, priority = LOW")
            return PriorityFlag.PRIORITY_LOW
        
        # Calculate age in months
        now = datetime.now()
        age_months = self._calculate_months_since(estimated_date, now)
        
        # Determine base priority based on age
        if age_months < high_priority_months:
            base_priority = PriorityFlag.PRIORITY_HIGH
        elif age_months < medium_priority_months:
            base_priority = PriorityFlag.PRIORITY_MEDIUM
        else:
            base_priority = PriorityFlag.PRIORITY_LOW
        
        # Downgrade by one level if confidence is LOW
        if confidence == ConfidenceLevel.LOW:
            if base_priority == PriorityFlag.PRIORITY_HIGH:
                final_priority = PriorityFlag.PRIORITY_MEDIUM
                self.logger.info(
                    f"Downgrading priority from HIGH to MEDIUM due to LOW confidence"
                )
            elif base_priority == PriorityFlag.PRIORITY_MEDIUM:
                final_priority = PriorityFlag.PRIORITY_LOW
                self.logger.info(
                    f"Downgrading priority from MEDIUM to LOW due to LOW confidence"
                )
            else:
                final_priority = base_priority
        else:
            final_priority = base_priority
        
        self.logger.info(
            f"Age: {age_months:.1f} months, Confidence: {confidence.value}, "
            f"Priority: {final_priority.value}"
        )
        
        return final_priority
    
    def _calculate_months_since(
        self,
        past_date: datetime,
        current_date: datetime
    ) -> float:
        """
        Calculate months elapsed since a past date.
        
        Args:
            past_date: Past date.
            current_date: Current date.
        
        Returns:
            Number of months elapsed (positive value).
        """
        delta = relativedelta(current_date, past_date)
        
        # Convert to total months
        total_months = delta.years * 12 + delta.months
        
        # Add fractional month from days
        if delta.days != 0:
            total_months += delta.days / 30.44
        
        return max(0.0, total_months)
    
    def _has_conflicts(self, signals: List[AgeSignal], threshold_months: float) -> bool:
        """
        Check if signals have conflicts (differ by > threshold months).
        
        Args:
            signals: List of age signals.
            threshold_months: Conflict threshold in months.
        
        Returns:
            True if conflicts exist, False otherwise.
        """
        if len(signals) < 2:
            return False
        
        # Check each pair
        for i in range(len(signals)):
            for j in range(i + 1, len(signals)):
                months_diff = abs(
                    self._calculate_months_since(signals[i].date, signals[j].date)
                )
                
                if months_diff > threshold_months:
                    return True
        
        return False
    
    def _signals_agree_within(
        self,
        signals: List[AgeSignal],
        threshold_months: float
    ) -> bool:
        """
        Check if all signals agree within threshold months.
        
        Args:
            signals: List of age signals.
            threshold_months: Agreement threshold in months.
        
        Returns:
            True if all signals agree within threshold, False otherwise.
        """
        if len(signals) < 2:
            return True
        
        # Get earliest and latest dates
        earliest = min(s.date for s in signals)
        latest = max(s.date for s in signals)
        
        # Calculate span
        span_months = self._calculate_months_since(earliest, latest)
        
        return span_months <= threshold_months
