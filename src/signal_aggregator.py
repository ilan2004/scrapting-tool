"""
Signal aggregator for combining age signals and resolving conflicts.

This module implements the SignalAggregator class that combines age signals
from multiple sources, assigns confidence weights, calculates weighted averages,
and detects conflicts between signals.
"""

from datetime import datetime
from typing import List, Optional
from dateutil.relativedelta import relativedelta

from src.models import AgeSignal, Conflict, DataSource
from src.config import Config, config as default_config
from src.logging_config import LoggerMixin


class AggregatedResult:
    """
    Result of signal aggregation.
    
    Contains the weighted average registration date, detected conflicts,
    and metadata about the aggregation process.
    """
    
    def __init__(self):
        """Initialize aggregated result."""
        self.weighted_average_date: Optional[datetime] = None
        self.signals: List[AgeSignal] = []
        self.conflicts: List[Conflict] = []
        self.has_conflicts: bool = False
        self.total_weight: float = 0.0
    
    def set_weighted_average(self, date: datetime, total_weight: float) -> None:
        """
        Set the weighted average date.
        
        Args:
            date: Weighted average registration date.
            total_weight: Total weight of all signals.
        """
        self.weighted_average_date = date
        self.total_weight = total_weight
    
    def add_conflict(self, conflict: Conflict) -> None:
        """
        Add a detected conflict.
        
        Args:
            conflict: Conflict between two signals.
        """
        self.conflicts.append(conflict)
        self.has_conflicts = True


class SignalAggregator(LoggerMixin):
    """
    Aggregator for combining age signals from multiple sources.
    
    This class implements the logic for:
    - Assigning confidence weights to signals based on source
    - Calculating weighted average registration dates
    - Detecting conflicts between signals (> 12 months apart)
    - Flagging businesses for manual review when conflicts exist
    
    Implements Requirements:
    - 3.1: Assign confidence weights based on source reliability
    - 3.6: Flag businesses with conflicts > 12 months for manual review
    - 4.1: Calculate weighted average registration date
    - 7.5: Highlight conflicting values in supporting evidence
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize signal aggregator.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        self.config = config or default_config
    
    def aggregate_signals(self, signals: List[AgeSignal]) -> AggregatedResult:
        """
        Aggregate age signals from multiple sources.
        
        This method:
        1. Validates and filters signals
        2. Detects conflicts between signals
        3. Calculates weighted average registration date
        4. Returns aggregated result with metadata
        
        Implements:
        - Requirement 3.1: Confidence weight assignment
        - Requirement 3.6: Conflict detection
        - Requirement 4.1: Weighted average calculation
        
        Args:
            signals: List of age signals to aggregate.
        
        Returns:
            AggregatedResult containing weighted average and conflicts.
        """
        result = AggregatedResult()
        result.signals = signals
        
        # Handle empty signals
        if not signals:
            self.logger.debug("No signals to aggregate")
            return result
        
        # Log aggregation start
        self.logger.info(
            f"Aggregating {len(signals)} signals from sources: "
            f"{[s.source.value for s in signals]}"
        )
        
        # Detect conflicts
        conflicts = self.detect_conflicts(signals)
        for conflict in conflicts:
            result.add_conflict(conflict)
        
        if conflicts:
            self.logger.warning(
                f"Detected {len(conflicts)} conflicts between signals"
            )
        
        # Calculate weighted average
        weighted_date = self._calculate_weighted_average(signals)
        
        if weighted_date:
            total_weight = sum(s.confidenceWeight for s in signals)
            result.set_weighted_average(weighted_date, total_weight)
            
            self.logger.info(
                f"Calculated weighted average date: {weighted_date.isoformat()} "
                f"(total weight: {total_weight:.2f})"
            )
        else:
            self.logger.warning("Could not calculate weighted average date")
        
        return result
    
    def detect_conflicts(self, signals: List[AgeSignal]) -> List[Conflict]:
        """
        Detect conflicts between age signals.
        
        A conflict occurs when two signals differ by more than the configured
        threshold (default: 12 months). This indicates inconsistent data that
        may require manual review.
        
        Implements Requirement 3.6: Detect conflicts > 12 months
        
        Args:
            signals: List of age signals to check for conflicts.
        
        Returns:
            List of detected conflicts.
        """
        conflicts = []
        
        # Need at least 2 signals to have conflicts
        if len(signals) < 2:
            return conflicts
        
        # Get conflict threshold from config
        threshold_months = self.config.scoring.conflictThresholdMonths
        
        # Compare each pair of signals
        for i in range(len(signals)):
            for j in range(i + 1, len(signals)):
                signal1 = signals[i]
                signal2 = signals[j]
                
                # Calculate difference in months
                months_diff = self._calculate_months_difference(
                    signal1.date,
                    signal2.date
                )
                
                # Check if difference exceeds threshold
                if abs(months_diff) > threshold_months:
                    conflict = Conflict(
                        signal1=signal1,
                        signal2=signal2,
                        monthsDifference=abs(months_diff)
                    )
                    conflicts.append(conflict)
                    
                    self.logger.warning(
                        f"Conflict detected: {signal1.source.value} "
                        f"({signal1.date.isoformat()}) vs "
                        f"{signal2.source.value} ({signal2.date.isoformat()}) - "
                        f"Difference: {abs(months_diff):.1f} months"
                    )
        
        return conflicts
    
    def _calculate_weighted_average(
        self,
        signals: List[AgeSignal]
    ) -> Optional[datetime]:
        """
        Calculate weighted average registration date.
        
        The weighted average is calculated by:
        1. Converting each date to a timestamp (seconds since epoch)
        2. Multiplying each timestamp by its confidence weight
        3. Summing the weighted timestamps
        4. Dividing by the total weight
        5. Converting back to a datetime
        
        Implements Requirement 4.1: Calculate weighted average
        
        Args:
            signals: List of age signals with confidence weights.
        
        Returns:
            Weighted average datetime, or None if calculation fails.
        """
        if not signals:
            return None
        
        try:
            # Calculate weighted sum of timestamps
            weighted_sum = 0.0
            total_weight = 0.0
            
            for signal in signals:
                # Convert datetime to timestamp (seconds since epoch)
                timestamp = signal.date.timestamp()
                
                # Add weighted timestamp
                weighted_sum += timestamp * signal.confidenceWeight
                total_weight += signal.confidenceWeight
            
            # Avoid division by zero
            if total_weight == 0:
                self.logger.warning("Total weight is zero, cannot calculate average")
                return None
            
            # Calculate weighted average timestamp
            avg_timestamp = weighted_sum / total_weight
            
            # Convert back to datetime
            avg_date = datetime.fromtimestamp(avg_timestamp)
            
            return avg_date
            
        except Exception as e:
            self.logger.error(
                f"Error calculating weighted average: {type(e).__name__}: {str(e)}"
            )
            return None
    
    def _calculate_months_difference(
        self,
        date1: datetime,
        date2: datetime
    ) -> float:
        """
        Calculate difference between two dates in months.
        
        This method calculates the approximate difference in months,
        accounting for varying month lengths.
        
        Args:
            date1: First date.
            date2: Second date.
        
        Returns:
            Difference in months (positive if date1 > date2).
        """
        # Use relativedelta for accurate month calculation
        delta = relativedelta(date1, date2)
        
        # Convert to total months (including fractional months from days)
        total_months = delta.years * 12 + delta.months
        
        # Add fractional month from days (approximate)
        if delta.days != 0:
            # Assume average month length of 30.44 days
            total_months += delta.days / 30.44
        
        return total_months
    
    def get_earliest_signal(self, signals: List[AgeSignal]) -> Optional[AgeSignal]:
        """
        Get the signal with the earliest date.
        
        Args:
            signals: List of age signals.
        
        Returns:
            Signal with earliest date, or None if list is empty.
        """
        if not signals:
            return None
        
        return min(signals, key=lambda s: s.date)
    
    def get_latest_signal(self, signals: List[AgeSignal]) -> Optional[AgeSignal]:
        """
        Get the signal with the latest date.
        
        Args:
            signals: List of age signals.
        
        Returns:
            Signal with latest date, or None if list is empty.
        """
        if not signals:
            return None
        
        return max(signals, key=lambda s: s.date)
    
    def get_signals_by_source(
        self,
        signals: List[AgeSignal],
        source: DataSource
    ) -> List[AgeSignal]:
        """
        Filter signals by data source.
        
        Args:
            signals: List of age signals.
            source: Data source to filter by.
        
        Returns:
            List of signals from the specified source.
        """
        return [s for s in signals if s.source == source]
    
    def get_date_range(
        self,
        signals: List[AgeSignal]
    ) -> tuple[Optional[datetime], Optional[datetime]]:
        """
        Get the date range spanned by signals.
        
        Args:
            signals: List of age signals.
        
        Returns:
            Tuple of (earliest_date, latest_date), or (None, None) if empty.
        """
        if not signals:
            return None, None
        
        earliest = self.get_earliest_signal(signals)
        latest = self.get_latest_signal(signals)
        
        return (
            earliest.date if earliest else None,
            latest.date if latest else None
        )
