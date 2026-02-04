"""
Command-line interface for Business Age Detection and Scoring Tool.

This module provides a CLI for processing businesses from CSV input.
"""

import argparse
import json
import sys
from typing import List

from src.business_age_detector import BusinessAgeDetector
from src.models import Business
from src.config import Config


def load_businesses_from_csv(filename: str) -> List[Business]:
    """
    Load businesses from CSV file.
    
    Args:
        filename: Input CSV filename.
    
    Returns:
        List of Business objects.
    """
    import csv
    
    businesses = []
    
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            # Create business from CSV row
            business = Business(
                name=row.get('name', ''),
                address=row.get('address', ''),
                googleMapsUrl=row.get('googleMapsUrl', ''),
                website=row.get('website'),
                phone=row.get('phone'),
                email=row.get('email'),
                category=row.get('category'),
                additionalFields={
                    k: v for k, v in row.items()
                    if k not in ['name', 'address', 'googleMapsUrl', 'website', 'phone', 'email', 'category']
                }
            )
            businesses.append(business)
    
    return businesses


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Business Age Detection and Scoring Tool'
    )
    
    parser.add_argument(
        'input_csv',
        help='Input CSV file with business data from Google Maps scraper'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='prioritized_leads.csv',
        help='Output CSV file for prioritized lead list (default: prioritized_leads.csv)'
    )
    
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='Bypass cache and re-scrape all data'
    )
    
    parser.add_argument(
        '--concurrency',
        type=int,
        default=5,
        help='Maximum concurrent data collection operations (default: 5)'
    )
    
    parser.add_argument(
        '--report',
        default='summary_report.json',
        help='Output file for summary report (default: summary_report.json)'
    )
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        print("Loading configuration...")
        config = Config.load_default()
        config.batchProcessing.maxConcurrency = args.concurrency
        
        # Initialize detector
        print("Initializing detector...")
        detector = BusinessAgeDetector(config)
        
        # Load businesses from CSV
        print(f"Loading businesses from {args.input_csv}...")
        businesses = load_businesses_from_csv(args.input_csv)
        print(f"Loaded {len(businesses)} businesses")
        
        # Generate lead list
        print(f"Processing businesses...")
        summary = detector.generate_lead_list(
            businesses,
            args.output,
            bypass_cache=args.refresh
        )
        
        # Save summary report
        with open(args.report, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"Processing Complete!")
        print(f"{'='*60}")
        print(f"Total businesses: {summary['total_businesses']}")
        print(f"Successful: {summary['successful']}")
        print(f"Failed: {summary['failed']}")
        print(f"Success rate: {summary['success_rate']:.1f}%")
        print(f"\nOutput files:")
        print(f"  - Lead list: {args.output}")
        print(f"  - Summary report: {args.report}")
        print(f"{'='*60}\n")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}", file=sys.stderr)
        return 1
    
    except Exception as e:
        import traceback
        print(f"Error: {type(e).__name__}: {str(e)}", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
