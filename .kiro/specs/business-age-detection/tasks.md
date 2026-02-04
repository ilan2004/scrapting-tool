# Implementation Plan: Business Age Detection and Scoring Tool

## Overview

This implementation plan breaks down the business age detection system into discrete coding tasks. The system will be built in Python with a modular architecture that allows for parallel data collection, caching, and batch processing. Each task builds incrementally, with early validation through tests to catch errors quickly.

## Tasks

- [x] 1. Set up project structure and core data models
  - Create Python project with virtual environment
  - Define data models (Business, AgeSignal, ScoredBusiness, ProcessingJob) using dataclasses or Pydantic
  - Set up logging configuration
  - Create configuration file for settings (rate limits, timeouts, cache duration, confidence weights)
  - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [ ]* 1.1 Write property test for data model preservation
  - **Property 2: Data Preservation Through Pipeline**
  - **Validates: Requirements 1.2, 1.3, 9.3**

- [x] 2. Implement input handler and validation
  - [x] 2.1 Create InputHandler class to accept business data
    - Implement validation for required fields (name, address, googleMapsUrl)
    - Handle missing optional fields gracefully
    - Generate unique business IDs from name + address hash
    - _Requirements: 1.1, 1.4_

  - [ ]* 2.2 Write property tests for input validation
    - **Property 1: Input Format Compatibility**
    - **Validates: Requirements 1.1**
    - **Property 3: Graceful Handling of Missing Optional Fields**
    - **Validates: Requirements 1.4**

- [x] 3. Implement cache manager
  - [x] 3.1 Create CacheManager class with file-based JSON storage
    - Implement getCachedSignals() to retrieve cached data
    - Implement storeCachedSignals() to save age signals with timestamps
    - Implement invalidateCache() to remove stale entries
    - Check cache freshness (< 30 days) and auto-invalidate old data (> 90 days)
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_

  - [ ]* 3.2 Write property tests for cache behavior
    - **Property 20: Cache Utilization**
    - **Validates: Requirements 12.1, 12.2, 12.5**
    - **Property 21: Cache Bypass on Refresh**
    - **Validates: Requirements 12.3**
    - **Property 22: Cache Invalidation**
    - **Validates: Requirements 12.4**

- [x] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement base scraper class and rate limiting
  - [x] 5.1 Create BaseScraper abstract class
    - Implement rate limiting (10 req/sec per source)
    - Implement exponential backoff for HTTP 429 errors
    - Implement 30-second timeout handling
    - Add User-Agent header to all requests
    - Implement error logging with timestamp, source, and details
    - _Requirements: 11.1, 11.2, 11.4, 11.5, 14.1, 14.4_

  - [ ]* 5.2 Write property tests for rate limiting and headers
    - **Property 18: Exponential Backoff on Rate Limiting**
    - **Validates: Requirements 11.4**
    - **Property 19: User-Agent Header Presence**
    - **Validates: Requirements 11.5**

- [x] 6. Implement source-specific scrapers
  - [x] 6.1 Implement ReviewScraper for Google Maps reviews
    - Extract first review date from Google Maps URL
    - Return AgeSignal with source=GOOGLE_REVIEWS, weight=0.6
    - _Requirements: 2.1_

  - [x] 6.2 Implement PhotoScraper for Google Maps photos
    - Extract earliest photo upload date from Google Maps
    - Return AgeSignal with source=PHOTOS, weight=0.4
    - _Requirements: 2.2_

  - [x] 6.3 Implement WHOISLookup for domain registration
    - Query WHOIS API for domain registration date
    - Skip if business has no website
    - Return AgeSignal with source=WHOIS, weight=0.8
    - _Requirements: 2.3, 10.1_

  - [x] 6.4 Implement CitationScraper for Yelp, Facebook, LinkedIn
    - Query each platform for business account creation date
    - Return AgeSignal with source=YELP/FACEBOOK/LINKEDIN, weight=0.6
    - _Requirements: 2.4_

  - [x] 6.5 Implement WaybackScraper for Wayback Machine
    - Query Wayback Machine API for first archive date
    - Skip if business has no website
    - Return AgeSignal with source=WAYBACK, weight=0.4
    - _Requirements: 2.5, 10.1_

  - [x] 6.6 Implement GovDBQuery for government databases
    - Query government business registration APIs (if available)
    - Return AgeSignal with source=GOVERNMENT, weight=1.0
    - _Requirements: 2.6_

  - [ ]* 6.7 Write property tests for scraper behavior
    - **Property 4: Multi-Source Data Collection Attempts**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6**
    - **Property 16: Domain-Based Signal Skipping**
    - **Validates: Requirements 10.1**

- [x] 7. Implement data collection orchestrator
  - [x] 7.1 Create DataCollectionOrchestrator class
    - Coordinate parallel scraping from all sources (configurable concurrency)
    - Handle source failures gracefully and continue with remaining sources
    - Track attempted and failed sources
    - Return collected AgeSignals with metadata
    - _Requirements: 2.7, 10.2, 10.3, 10.4_

  - [ ]* 7.2 Write property tests for error resilience
    - **Property 5: Error Resilience in Data Collection**
    - **Validates: Requirements 2.7, 10.2, 10.3**
    - **Property 17: Minimum Signal Processing**
    - **Validates: Requirements 10.4**

- [x] 8. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Implement signal aggregator
  - [x] 9.1 Create SignalAggregator class
    - Assign confidence weights to each signal based on source
    - Calculate weighted average registration date
    - Detect conflicts (signals differing by > 12 months)
    - Flag businesses with conflicts for manual review
    - _Requirements: 3.1, 3.6, 4.1, 7.5_

  - [ ]* 9.2 Write property tests for aggregation logic
    - **Property 6: Confidence Weight Assignment**
    - **Validates: Requirements 3.1**
    - **Property 7: Conflict Detection**
    - **Validates: Requirements 3.6, 7.5**
    - **Property 8: Weighted Average Calculation**
    - **Validates: Requirements 4.1**

  - [ ]* 9.3 Write unit tests for confidence weight examples
    - Test Government = 1.0, WHOIS = 0.8, Reviews/Citations = 0.6, Photos/Wayback = 0.4
    - _Requirements: 3.2, 3.3, 3.4, 3.5_

- [x] 10. Implement score calculator
  - [x] 10.1 Create ScoreCalculator class
    - Implement calculateNewnessScore() with logarithmic decay formula
    - Implement calculateConfidenceLevel() based on signal agreement
    - Implement calculateDateRange() based on signals and confidence
    - Handle edge cases (no signals, single signal, conflicting signals)
    - _Requirements: 4.2, 4.3, 4.4, 4.5, 5.1, 5.2, 5.3, 5.4, 5.5, 6.1, 6.2, 6.3, 6.4, 6.5_

  - [ ]* 10.2 Write property tests for score calculation
    - **Property 9: Newness Score Calculation**
    - **Validates: Requirements 4.4**
    - **Property 10: Confidence Level Determination**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4**
    - **Property 11: Date Range Calculation**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**

  - [ ]* 10.3 Write unit tests for edge cases
    - Test score = 100 for age ≤ 1 month
    - Test score = 0 for age ≥ 60 months
    - Test score = -1 for no signals
    - Test confidence = NONE for no signals
    - Test date range = null for no signals
    - _Requirements: 4.2, 4.3, 4.5, 5.5, 6.5_

- [x] 11. Implement priority flag assignment
  - [x] 11.1 Add priority flag logic to ScoreCalculator
    - Assign PRIORITY_HIGH for age < 6 months OR score > 80
    - Assign PRIORITY_MEDIUM for age 6-12 months
    - Assign PRIORITY_LOW for age > 12 months
    - Downgrade by one level if confidence is LOW
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

  - [ ]* 11.2 Write property test for priority assignment
    - **Property 13: Priority Flag Assignment**
    - **Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5**

- [x] 12. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 13. Implement output generator
  - [x] 13.1 Create OutputGenerator class
    - Build ScoredBusiness records with all original fields preserved
    - Include all age signals with source, date, weight, timestamp
    - Include attempted and failed sources lists
    - Include conflict information in supporting evidence
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 9.4_

  - [x] 13.2 Implement lead list sorting
    - Sort by newness score (descending)
    - Secondary sort by confidence level (HIGH > MEDIUM > LOW > NONE)
    - Tertiary sort by business name (alphabetical)
    - _Requirements: 9.1, 9.2_

  - [x] 13.3 Implement CSV export
    - Export sorted lead list to CSV with proper escaping
    - Include all fields from original data plus age detection results
    - _Requirements: 9.5_

  - [ ]* 13.4 Write property tests for output generation
    - **Property 12: Output Completeness**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.4, 9.4**
    - **Property 14: Lead List Sorting**
    - **Validates: Requirements 9.1, 9.2**
    - **Property 15: CSV Export Format**
    - **Validates: Requirements 9.5**

- [x] 14. Implement batch processing
  - [x] 14.1 Create BatchProcessor class
    - Accept array of business records
    - Create ProcessingJob with job ID and total count
    - Process businesses in parallel (configurable concurrency)
    - Track progress (processedCount, successCount, failedCount)
    - Continue processing on individual failures
    - Collect errors for final report
    - _Requirements: 13.1, 13.2, 13.3, 13.4_

  - [ ]* 14.2 Write property tests for batch processing
    - **Property 23: Batch Input Acceptance**
    - **Validates: Requirements 13.1**
    - **Property 24: Progress Tracking Accuracy**
    - **Validates: Requirements 13.3**
    - **Property 25: Batch Error Isolation**
    - **Validates: Requirements 13.4**

- [x] 15. Implement error reporting and logging
  - [x] 15.1 Enhance logging throughout the system
    - Log all data source failures with required details
    - Log all HTTP requests and responses
    - Log conflicts when confidence is LOW
    - _Requirements: 14.1, 14.4, 14.5_

  - [x] 15.2 Implement summary report generation
    - Calculate success rates for each data source
    - Report total processed, successful, and failed counts
    - Include error details in report
    - _Requirements: 14.2, 14.3_

  - [ ]* 15.3 Write property tests for logging and reporting
    - **Property 26: Error Logging Completeness**
    - **Validates: Requirements 14.1**
    - **Property 27: Summary Report Generation**
    - **Validates: Requirements 14.2, 14.3**
    - **Property 28: HTTP Request Logging**
    - **Validates: Requirements 14.4**
    - **Property 29: Conflict Logging**
    - **Validates: Requirements 14.5**

- [x] 16. Wire all components together
  - [x] 16.1 Create main BusinessAgeDetector class
    - Integrate InputHandler, CacheManager, DataCollectionOrchestrator, SignalAggregator, ScoreCalculator, OutputGenerator, BatchProcessor
    - Implement main process() method that orchestrates the full pipeline
    - Handle cache checks before data collection
    - Generate final output with CSV export and summary report
    - _Requirements: All requirements_

  - [x] 16.2 Create CLI interface
    - Accept input CSV from Google Maps scraper
    - Accept optional flags (--refresh to bypass cache, --concurrency for parallel processing)
    - Output prioritized lead list CSV and summary report
    - _Requirements: 1.1, 12.3, 13.2_

- [x] 17. Final checkpoint - Ensure all tests pass
  - Run full test suite (unit tests + property tests)
  - Verify all 29 properties are tested
  - Ensure test coverage meets requirements (85% line, 80% branch)
  - Ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests use Python's `hypothesis` library with minimum 100 iterations
- Each property test is tagged with: `# Feature: business-age-detection, Property N: [property text]`
- Checkpoints ensure incremental validation throughout development
- The system is designed for modularity - each component can be tested independently
