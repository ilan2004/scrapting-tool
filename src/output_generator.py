"""
Output generator for creating prioritized lead lists and CSV exports.

This module implements the OutputGenerator class that formats results,
sorts lead lists, and exports to CSV format.
"""

import csv
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.models import ScoredBusiness, ConfidenceLevel, PriorityFlag
from src.config import Config, config as default_config
from src.logging_config import LoggerMixin


class OutputGenerator(LoggerMixin):
    """
    Generator for formatted output and CSV exports.
    
    This class handles:
    - Building ScoredBusiness records with all original fields preserved
    - Sorting lead lists by newness score, confidence, and name
    - Exporting to CSV format with proper escaping
    
    Implements Requirements:
    - 7.1, 7.2, 7.3, 7.4, 9.4: Output completeness
    - 9.1, 9.2: Lead list sorting
    - 9.5: CSV export
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize output generator.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        self.config = config or default_config
    
    def generate_lead_list(self, results: List[ScoredBusiness]) -> List[ScoredBusiness]:
        """
        Generate prioritized lead list from scored businesses.
        
        Sorts businesses by:
        1. Newness score (descending)
        2. Confidence level (HIGH > MEDIUM > LOW > NONE)
        3. Business name (alphabetical)
        
        Implements Requirements 9.1, 9.2
        
        Args:
            results: List of scored businesses.
        
        Returns:
            Sorted list of scored businesses.
        """
        self.logger.info(f"Generating lead list from {len(results)} businesses")
        
        # Define confidence level ordering
        confidence_order = {
            ConfidenceLevel.HIGH: 0,
            ConfidenceLevel.MEDIUM: 1,
            ConfidenceLevel.LOW: 2,
            ConfidenceLevel.NONE: 3,
        }
        
        # Sort by newness score (desc), confidence level, business name
        sorted_results = sorted(
            results,
            key=lambda x: (
                -x.newnessScore if x.newnessScore != -1 else float('-inf'),
                confidence_order.get(x.confidenceLevel, 999),
                x.business.name.lower()
            )
        )
        
        self.logger.info(f"Lead list sorted: {len(sorted_results)} businesses")
        
        return sorted_results
    
    def export_to_csv(
        self,
        lead_list: List[ScoredBusiness],
        filename: str
    ) -> None:
        """
        Export lead list to CSV file.
        
        Includes all original business fields plus age detection results.
        Uses proper CSV escaping and quoting.
        
        Implements Requirement 9.5
        
        Args:
            filename: Output CSV filename.
            lead_list: Sorted list of scored businesses.
        """
        self.logger.info(f"Exporting {len(lead_list)} businesses to CSV: {filename}")
        
        if not lead_list:
            self.logger.warning("No businesses to export")
            return
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                # Define CSV headers
                headers = self._get_csv_headers(lead_list[0])
                
                writer = csv.DictWriter(
                    csvfile,
                    fieldnames=headers,
                    quoting=csv.QUOTE_MINIMAL,
                    escapechar='\\'
                )
                
                # Write header row
                writer.writeheader()
                
                # Write data rows
                for scored_business in lead_list:
                    row = self._scored_business_to_dict(scored_business)
                    writer.writerow(row)
            
            self.logger.info(f"Successfully exported to {filename}")
            
        except Exception as e:
            self.logger.error(f"Failed to export CSV: {type(e).__name__}: {str(e)}")
            raise
    
    def _get_csv_headers(self, sample: ScoredBusiness) -> List[str]:
        """
        Get CSV headers from a sample scored business.
        
        Args:
            sample: Sample scored business to extract headers from.
        
        Returns:
            List of header names.
        """
        # Core business fields
        headers = [
            'id',
            'name',
            'address',
            'googleMapsUrl',
            'website',
            'phone',
            'email',
            'category',
        ]
        
        # Add additional fields from business
        for key in sample.business.additionalFields.keys():
            if key not in headers:
                headers.append(key)
        
        # Age detection fields
        headers.extend([
            'newnessScore',
            'confidenceLevel',
            'estimatedRegistrationDate',
            'registrationDateRangeStart',
            'registrationDateRangeEnd',
            'priorityFlag',
            'signalCount',
            'signalSources',
            'conflictCount',
            'attemptedSources',
            'failedSources',
        ])
        
        return headers
    
    def _scored_business_to_dict(self, scored: ScoredBusiness) -> Dict[str, Any]:
        """
        Convert scored business to dictionary for CSV export.
        
        Args:
            scored: Scored business record.
        
        Returns:
            Dictionary with all fields.
        """
        # Start with business fields
        row = {
            'id': scored.business.id,
            'name': scored.business.name,
            'address': scored.business.address,
            'googleMapsUrl': scored.business.googleMapsUrl,
            'website': scored.business.website or '',
            'phone': scored.business.phone or '',
            'email': scored.business.email or '',
            'category': scored.business.category or '',
        }
        
        # Add additional fields
        row.update(scored.business.additionalFields)
        
        # Add age detection fields
        row.update({
            'newnessScore': scored.newnessScore,
            'confidenceLevel': scored.confidenceLevel.value,
            'estimatedRegistrationDate': (
                scored.estimatedRegistrationDate.isoformat()
                if scored.estimatedRegistrationDate else ''
            ),
            'registrationDateRangeStart': (
                scored.registrationDateRange.start.isoformat()
                if scored.registrationDateRange.start else ''
            ),
            'registrationDateRangeEnd': (
                scored.registrationDateRange.end.isoformat()
                if scored.registrationDateRange.end else ''
            ),
            'priorityFlag': scored.priorityFlag.value,
            'signalCount': len(scored.supportingEvidence.signals),
            'signalSources': ','.join([
                s.source.value for s in scored.supportingEvidence.signals
            ]),
            'conflictCount': len(scored.supportingEvidence.conflicts),
            'attemptedSources': ','.join([
                s.value for s in scored.supportingEvidence.attemptedSources
            ]),
            'failedSources': ','.join([
                s.value for s in scored.supportingEvidence.failedSources
            ]),
        })
        
        return row
    
    def generate_summary_report(self, results: List[ScoredBusiness]) -> Dict[str, Any]:
        """
        Generate summary report with statistics.
        
        Implements Requirements 14.2, 14.3
        
        Args:
            results: List of scored businesses.
        
        Returns:
            Dictionary with summary statistics.
        """
        self.logger.info("Generating summary report")
        
        if not results:
            return {
                'total_businesses': 0,
                'successful': 0,
                'failed': 0,
                'success_rate': 0.0,
            }
        
        # Count by confidence level
        confidence_counts = {
            ConfidenceLevel.HIGH: 0,
            ConfidenceLevel.MEDIUM: 0,
            ConfidenceLevel.LOW: 0,
            ConfidenceLevel.NONE: 0,
        }
        
        # Count by priority flag
        priority_counts = {
            PriorityFlag.PRIORITY_HIGH: 0,
            PriorityFlag.PRIORITY_MEDIUM: 0,
            PriorityFlag.PRIORITY_LOW: 0,
        }
        
        # Count successful vs failed
        successful = 0
        failed = 0
        
        # Track source success rates
        source_attempts = {}
        source_successes = {}
        
        for scored in results:
            # Confidence level
            confidence_counts[scored.confidenceLevel] += 1
            
            # Priority flag
            priority_counts[scored.priorityFlag] += 1
            
            # Success/failure
            if scored.newnessScore != -1:
                successful += 1
            else:
                failed += 1
            
            # Source statistics
            for source in scored.supportingEvidence.attemptedSources:
                source_attempts[source] = source_attempts.get(source, 0) + 1
            
            for signal in scored.supportingEvidence.signals:
                source_successes[signal.source] = source_successes.get(signal.source, 0) + 1
        
        # Calculate source success rates
        source_stats = {}
        for source in source_attempts:
            attempts = source_attempts[source]
            successes = source_successes.get(source, 0)
            success_rate = (successes / attempts * 100) if attempts > 0 else 0.0
            source_stats[source.value] = {
                'attempts': attempts,
                'successes': successes,
                'success_rate': success_rate,
            }
        
        # Build summary report
        report = {
            'total_businesses': len(results),
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / len(results) * 100) if results else 0.0,
            'confidence_distribution': {
                k.value: v for k, v in confidence_counts.items()
            },
            'priority_distribution': {
                k.value: v for k, v in priority_counts.items()
            },
            'source_statistics': source_stats,
            'generated_at': datetime.now().isoformat(),
        }
        
        self.logger.info(
            f"Summary: {successful}/{len(results)} successful "
            f"({report['success_rate']:.1f}%)"
        )
        
        return report


from typing import Optional  # Add this import at the top
