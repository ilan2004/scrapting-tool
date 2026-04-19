# Design Document: Business Age Detection and Scoring Tool

## Overview

The Business Age Detection and Scoring Tool is a multi-source data aggregation system that estimates business registration dates by collecting and analyzing age signals from various online sources. The system integrates with an existing Google Maps scraper to enhance lead data with newness scores, confidence levels, and prioritization flags for ERP sales targeting.

The core challenge is that exact business registration dates are rarely available from public sources. The system addresses this by:
1. Collecting multiple proxy signals (first review dates, domain ages, citation platform dates, etc.)
2. Assigning confidence weights to each signal based on reliability
3. Computing a weighted estimate of registration date
4. Generating a 0-100 newness score with confidence assessment
5. Producing prioritized lead lists for sales teams

## Architecture

### High-Level Architecture

```mermaid
graph TB
    GMS[Google Maps Scraper] --> Input[Input Handler]
    Input --> Cache{Cache Check}
    Cache -->|Hit| Output[Output Generator]
    Cache -->|Miss| Orchestrator[Data Collection Orchestrator]
    
    Orchestrator --> Reviews[Review Scraper]
    Orchestrator --> Photos[Photo Scraper]
    Orchestrator --> WHOIS[WHOIS Lookup]
    Orchestrator --> Citations[Citation Scraper]
    Orchestrator --> Wayback[Wayback Machine]
    Orchestrator --> GovDB[Government DB Query]
    
    Reviews --> Aggregator[Signal Aggregator]
    Photos --> Aggregator
    WHOIS --> Aggregator
    Citations --> Aggregator
    Wayback --> Aggregator
    GovDB --> Aggregator
    
    Aggregator --> Scorer[Score Calculator]
    Scorer --> Cache
    Scorer --> Output
    Output --> CSV[CSV Export]
    Output --> Report[Summary Report]
```

### Component Layers

1. **Input Layer**: Accepts business data from Google Maps scraper
2. **Cache Layer**: Stores and retrieves previously collected age signals
3. **Collection Layer**: Parallel data scrapers for each source
4. **Aggregation Layer**: Combines signals and resolves conflicts
5. **Scoring Layer**: Calculates newness scores and confidence levels
6. **Output Layer**: Generates prioritized lead lists and reports

### Data Flow

1. Business records enter through Input Handler
2. Cache is checked for recent age signals (< 30 days old)
3. If cache miss, Data Collection Orchestrator spawns parallel scrapers
4. Each scraper collects age signals with rate limiting and error handling
5. Signal Aggregator combines results and assigns confidence weights
6. Score Calculator computes newness score, confidence level, and date range
7. Results are cached and passed to Output Generator
8. Output Generator produces CSV with prioritized leads

## Components and Interfaces

### 1. Input Handler

**Responsibility**: Accept and validate business data from Google Maps scraper

**Interface**:
```
function processBusinessBatch(businesses: Business[]): ProcessingJob
  Input: Array of business records from Google Maps scraper
  Output: Processing job ID for tracking
  
function validateBusinessRecord(business: Business): ValidationResult
  Input: Single business record
  Output: Validation result with any errors
```

**Key Fields**:
- Business name (required)
- Address (required)
- Website URL (optional)
- Google Maps URL (required for review scraping)
- Contact information (preserved, not used for age detection)

### 2. Cache Manager

**Responsibility**: Store and retrieve age signals to avoid redundant scraping

**Interface**:
```
function getCachedSignals(businessId: string): CachedSignals | null
  Input: Unique business identifier
  Output: Cached age signals if available and fresh (< 30 days)
  
function storeCachedSignals(businessId: string, signals: AgeSignal[], timestamp: Date): void
  Input: Business ID, collected signals, collection timestamp
  Output: None (stores in cache)
  
function invalidateCache(businessId: string): void
  Input: Business identifier
  Output: None (removes from cache)
```

**Storage**: File-based JSON cache with business ID as key

### 3. Data Collection Orchestrator

**Responsibility**: Coordinate parallel data collection from multiple sources

**Interface**:
```
function collectAgeSignals(business: Business): Promise<AgeSignal[]>
  Input: Business record
  Output: Array of age signals from all available sources
  
function collectFromSource(business: Business, source: DataSource): Promise<AgeSignal | null>
  Input: Business record and specific data source
  Output: Single age signal or null if unavailable
```

**Concurrency**: Configurable parallel requests (default: 5 concurrent sources)

**Timeout**: 30 seconds per source

### 4. Source-Specific Scrapers

Each scraper implements the same interface but targets different data sources:

**Interface**:
```
function scrape(business: Business): Promise<AgeSignal | null>
  Input: Business record
  Output: Age signal with date and confidence weight, or null
```

**Scrapers**:
- **ReviewScraper**: Extracts first Google review date from Google Maps
- **PhotoScraper**: Finds earliest photo upload date from Google Maps
- **WHOISLookup**: Queries domain registration date via WHOIS API
- **CitationScraper**: Checks Yelp, Facebook, LinkedIn for account creation dates
- **WaybackScraper**: Queries Wayback Machine for first website archive
- **GovDBQuery**: Queries government business registration databases (when available)

**Rate Limiting**: Each scraper implements exponential backoff and respects 10 req/sec limit

### 5. Signal Aggregator

**Responsibility**: Combine age signals and resolve conflicts

**Interface**:
```
function aggregateSignals(signals: AgeSignal[]): AggregatedResult
  Input: Array of age signals from various sources
  Output: Aggregated result with weighted date estimate and conflict flags
  
function detectConflicts(signals: AgeSignal[]): Conflict[]
  Input: Array of age signals
  Output: Array of conflicts where signals differ by > 12 months
```

**Confidence Weights** (used for weighted average):
- Government registration: 1.0
- WHOIS domain age: 0.8
- First review date: 0.6
- Citation platform dates: 0.6
- Photo upload dates: 0.4
- Wayback Machine: 0.4

**Conflict Resolution**: When signals differ by > 12 months, flag for manual review but still compute weighted average

### 6. Score Calculator

**Responsibility**: Calculate newness score, confidence level, and date range

**Interface**:
```
function calculateNewnessScore(estimatedDate: Date): number
  Input: Estimated registration date
  Output: Newness score (0-100)
  
function calculateConfidenceLevel(signals: AgeSignal[]): ConfidenceLevel
  Input: Array of age signals
  Output: Confidence level (none/low/medium/high)
  
function calculateDateRange(signals: AgeSignal[], confidence: ConfidenceLevel): DateRange
  Input: Age signals and confidence level
  Output: Estimated registration date range
```

**Newness Score Formula**:
```
age_in_months = months_since(estimated_date)
if age_in_months <= 1: score = 100
else if age_in_months >= 60: score = 0
else: score = 100 * (1 - log(age_in_months) / log(60))
```

This logarithmic decay gives higher scores to very new businesses and gradually decreases.

**Confidence Level Logic**:
- High: 3+ signals agreeing within 6 months
- Medium: 2 signals agreeing within 12 months
- Low: 1 signal OR conflicting signals
- None: 0 signals

**Date Range Calculation**:
- High confidence: earliest_signal ± 1 month
- Medium/Low confidence: earliest_signal - 3 months to latest_signal + 3 months
- None: null

### 7. Output Generator

**Responsibility**: Format results and generate prioritized lead lists

**Interface**:
```
function generateLeadList(results: ScoredBusiness[]): LeadList
  Input: Array of businesses with scores and evidence
  Output: Sorted and prioritized lead list
  
function exportToCSV(leadList: LeadList, filename: string): void
  Input: Lead list and output filename
  Output: None (writes CSV file)
  
function generateSummaryReport(results: ScoredBusiness[]): Report
  Input: Array of scored businesses
  Output: Summary report with statistics
```

**Sorting Priority**:
1. Newness score (descending)
2. Confidence level (high > medium > low)
3. Business name (alphabetical)

**Priority Flags**:
- Priority_High: < 6 months OR newness score > 80
- Priority_Medium: 6-12 months
- Priority_Low: > 12 months
- Downgrade by one level if confidence is low

## Data Models

### Business (Input)
```
{
  id: string (generated from name + address hash)
  name: string
  address: string
  website: string | null
  googleMapsUrl: string
  phone: string | null
  email: string | null
  category: string | null
  // ... other fields from Google Maps scraper preserved
}
```

### AgeSignal
```
{
  source: DataSource (enum: GOOGLE_REVIEWS, PHOTOS, WHOIS, YELP, FACEBOOK, LINKEDIN, WAYBACK, GOVERNMENT)
  date: Date
  confidenceWeight: number (0.0 - 1.0)
  collectedAt: Date
  metadata: object (source-specific details)
}
```

### ScoredBusiness (Output)
```
{
  // All original Business fields preserved
  newnessScore: number (-1 for insufficient data, 0-100 otherwise)
  confidenceLevel: ConfidenceLevel (enum: NONE, LOW, MEDIUM, HIGH)
  estimatedRegistrationDate: Date | null
  registrationDateRange: {
    start: Date | null
    end: Date | null
  }
  priorityFlag: PriorityFlag (enum: PRIORITY_HIGH, PRIORITY_MEDIUM, PRIORITY_LOW)
  supportingEvidence: {
    signals: AgeSignal[]
    conflicts: Conflict[]
    attemptedSources: DataSource[]
    failedSources: DataSource[]
  }
}
```

### ProcessingJob
```
{
  jobId: string
  totalBusinesses: number
  processedCount: number
  successCount: number
  failedCount: number
  status: JobStatus (enum: PENDING, RUNNING, COMPLETED, FAILED)
  startedAt: Date
  completedAt: Date | null
  errors: Error[]
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Input Format Compatibility
*For any* business record in the expected Google Maps scraper format (with required fields: name, address, googleMapsUrl), the system should accept it without errors and begin processing.
**Validates: Requirements 1.1**

### Property 2: Data Preservation Through Pipeline
*For any* business record with arbitrary fields, after processing, the output should contain all original fields plus the new age detection fields (newnessScore, confidenceLevel, estimatedRegistrationDate, registrationDateRange, priorityFlag, supportingEvidence).
**Validates: Requirements 1.2, 1.3, 9.3**

### Property 3: Graceful Handling of Missing Optional Fields
*For any* business record with missing optional fields (website, phone, email, category), the system should complete processing successfully and produce valid output.
**Validates: Requirements 1.4**

### Property 4: Multi-Source Data Collection Attempts
*For any* business record, the system should attempt to collect age signals from all applicable sources (reviews, photos, WHOIS if website exists, citations, Wayback if website exists, government DB if available).
**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6**

### Property 5: Error Resilience in Data Collection
*For any* business and any subset of failing data sources, the system should continue processing with remaining sources and produce results based on available signals.
**Validates: Requirements 2.7, 10.2, 10.3**

### Property 6: Confidence Weight Assignment
*For any* age signal collected from a known data source, it should be assigned the appropriate confidence weight according to source reliability (Government: 1.0, WHOIS: 0.8, Reviews/Citations: 0.6, Photos/Wayback: 0.4).
**Validates: Requirements 3.1**

### Property 7: Conflict Detection
*For any* set of age signals where the earliest and latest dates differ by more than 12 months, the system should flag the business for manual review and mark conflicts in the supporting evidence.
**Validates: Requirements 3.6, 7.5**

### Property 8: Weighted Average Calculation
*For any* non-empty collection of age signals with confidence weights, the system should calculate a weighted average registration date where each signal contributes proportionally to its weight.
**Validates: Requirements 4.1**

### Property 9: Newness Score Calculation
*For any* estimated registration date, the newness score should follow the logarithmic decay formula: score = 100 for age ≤ 1 month, score = 0 for age ≥ 60 months, and score = 100 * (1 - log(age_months) / log(60)) for ages in between.
**Validates: Requirements 4.4**

### Property 10: Confidence Level Determination
*For any* set of age signals, the confidence level should be: HIGH if 3+ signals agree within 6 months, MEDIUM if 2 signals agree within 12 months, LOW if only 1 signal or signals conflict by > 12 months, NONE if no signals.
**Validates: Requirements 5.1, 5.2, 5.3, 5.4**

### Property 11: Date Range Calculation
*For any* non-empty set of age signals and calculated confidence level, the registration date range should be: (earliest_signal - 1 month, latest_signal + 1 month) for HIGH confidence, or (earliest_signal - 3 months, latest_signal + 3 months) for MEDIUM/LOW confidence.
**Validates: Requirements 6.1, 6.2, 6.3, 6.4**

### Property 12: Output Completeness
*For any* processed business, the output should include all collected age signals with their source, date, confidence weight, and collection timestamp, plus lists of attempted and failed sources.
**Validates: Requirements 7.1, 7.2, 7.3, 7.4, 9.4**

### Property 13: Priority Flag Assignment
*For any* business with an estimated registration date, the priority flag should be: PRIORITY_HIGH if age < 6 months OR newness score > 80, PRIORITY_MEDIUM if age is 6-12 months, PRIORITY_LOW if age > 12 months, with downgrade by one level if confidence is LOW.
**Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5**

### Property 14: Lead List Sorting
*For any* list of scored businesses, the output should be sorted first by newness score (descending), then by confidence level (HIGH > MEDIUM > LOW > NONE), then by business name (alphabetical).
**Validates: Requirements 9.1, 9.2**

### Property 15: CSV Export Format
*For any* lead list, the CSV export should be valid CSV format with headers and all required fields properly escaped and quoted.
**Validates: Requirements 9.5**

### Property 16: Domain-Based Signal Skipping
*For any* business without a website URL, the system should skip WHOIS and Wayback Machine scrapers but still process other sources successfully.
**Validates: Requirements 10.1**

### Property 17: Minimum Signal Processing
*For any* business with at least one successfully collected age signal, the system should complete processing and produce a valid scored business record with newness score ≥ 0.
**Validates: Requirements 10.4**

### Property 18: Exponential Backoff on Rate Limiting
*For any* data source that returns an HTTP 429 (rate limit) error, subsequent retry attempts should use exponentially increasing delays (e.g., 1s, 2s, 4s, 8s).
**Validates: Requirements 11.4**

### Property 19: User-Agent Header Presence
*For any* HTTP request made by the system, the request should include a User-Agent header identifying the system and contact information.
**Validates: Requirements 11.5**

### Property 20: Cache Utilization
*For any* business that was analyzed within the last 30 days, the system should use cached age signals (with their collection timestamps) instead of re-scraping, unless explicit refresh is requested.
**Validates: Requirements 12.1, 12.2, 12.5**

### Property 21: Cache Bypass on Refresh
*For any* business when refresh flag is set to true, the system should bypass the cache and re-scrape all age signals regardless of cache freshness.
**Validates: Requirements 12.3**

### Property 22: Cache Invalidation
*For any* cached age signals with collection timestamp older than 90 days, the system should treat them as invalid and re-scrape.
**Validates: Requirements 12.4**

### Property 23: Batch Input Acceptance
*For any* array of business records, the system should accept the batch and create a processing job with accurate total count.
**Validates: Requirements 13.1**

### Property 24: Progress Tracking Accuracy
*For any* batch processing job, the progress percentage should equal (processedCount / totalBusinesses) * 100 and should be monotonically increasing.
**Validates: Requirements 13.3**

### Property 25: Batch Error Isolation
*For any* batch containing businesses that fail processing, the system should continue processing remaining businesses and include all failures in the final error report.
**Validates: Requirements 13.4**

### Property 26: Error Logging Completeness
*For any* data source failure, the system should create a log entry containing timestamp, business identifier, source name, and error details.
**Validates: Requirements 14.1**

### Property 27: Summary Report Generation
*For any* completed processing job, the system should generate a summary report showing success rates for each data source and total counts of processed, successful, and failed businesses.
**Validates: Requirements 14.2, 14.3**

### Property 28: HTTP Request Logging
*For any* HTTP request made to external data sources, the system should create a log entry with request details and response status.
**Validates: Requirements 14.4**

### Property 29: Conflict Logging
*For any* business with LOW confidence due to conflicting signals (> 12 months apart), the system should log the conflicting signal values for manual review.
**Validates: Requirements 14.5**

## Error Handling

### Error Categories

1. **Input Validation Errors**
   - Missing required fields (name, address, googleMapsUrl)
   - Invalid data types
   - Malformed URLs
   - **Handling**: Reject business record, log error, continue with batch

2. **Data Source Errors**
   - Network timeouts (> 30 seconds)
   - HTTP errors (4xx, 5xx)
   - Rate limiting (429)
   - Invalid responses
   - **Handling**: Log error, mark source as failed, continue with other sources

3. **Cache Errors**
   - Cache file corruption
   - Disk space issues
   - Permission errors
   - **Handling**: Log warning, bypass cache, continue processing

4. **Calculation Errors**
   - No age signals available
   - Invalid date values
   - Arithmetic errors
   - **Handling**: Set newness score to -1, confidence to NONE, log error

5. **Output Errors**
   - CSV write failures
   - Disk space issues
   - Permission errors
   - **Handling**: Retry once, if fails, log error and return in-memory results

### Error Recovery Strategies

**Retry Logic**:
- Network errors: Retry up to 3 times with exponential backoff
- Rate limiting: Exponential backoff starting at 1 second
- Timeouts: No retry (move to next source)

**Graceful Degradation**:
- If cache fails: Continue without caching
- If some sources fail: Use available signals
- If all sources fail: Output business with score -1
- If CSV export fails: Provide JSON output

**Error Propagation**:
- Individual source errors: Logged but not propagated
- Batch processing errors: Collected and reported at end
- Critical errors (invalid input): Propagated immediately

## Testing Strategy

### Dual Testing Approach

This system requires both unit tests and property-based tests for comprehensive coverage:

**Unit Tests** focus on:
- Specific examples of confidence weight assignments (Government = 1.0, WHOIS = 0.8, etc.)
- Edge cases (empty signals, single signal, all sources failing)
- Boundary conditions (exactly 6 months, exactly 12 months, exactly 30 days cache)
- Error conditions (network failures, invalid responses, malformed data)
- Integration points (cache read/write, CSV export, HTTP requests)

**Property-Based Tests** focus on:
- Universal properties that hold for all inputs
- Data preservation through the pipeline
- Score calculation correctness across all possible dates
- Confidence level logic across all signal combinations
- Sorting and prioritization across all possible lead lists
- Error resilience across all possible failure scenarios

### Property-Based Testing Configuration

**Library Selection**: 
- Python: Use `hypothesis` library
- TypeScript/JavaScript: Use `fast-check` library
- Java: Use `jqwik` library

**Test Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with: `Feature: business-age-detection, Property N: [property text]`
- Use shrinking to find minimal failing examples
- Set random seed for reproducibility

**Generator Strategies**:
- Business records: Generate with required fields + random optional fields
- Age signals: Generate with valid sources, dates within last 10 years, appropriate weights
- Date ranges: Generate dates from 1 month to 10 years ago
- Signal conflicts: Generate intentionally conflicting dates (> 12 months apart)
- Batch sizes: Generate from 1 to 1000 businesses

### Test Coverage Requirements

**Minimum Coverage**:
- Line coverage: 85%
- Branch coverage: 80%
- Property test coverage: All 29 properties must have corresponding tests

**Critical Paths**:
- Data collection orchestration (all source combinations)
- Score calculation (all date ranges)
- Confidence level determination (all signal combinations)
- Priority flag assignment (all score/confidence combinations)
- Error handling (all error types)

### Integration Testing

**External Service Mocking**:
- Mock HTTP responses for all data sources
- Simulate rate limiting, timeouts, errors
- Test cache behavior with file system mocks
- Test CSV export with file system mocks

**End-to-End Scenarios**:
1. Happy path: All sources return data, high confidence result
2. Partial data: Some sources fail, medium confidence result
3. Minimal data: Only one source succeeds, low confidence result
4. No data: All sources fail, score = -1
5. Cached data: Second request uses cache
6. Batch processing: 100 businesses with mixed results

### Performance Testing

While not part of unit/property tests, the following should be validated:
- 100 businesses processed in < 30 minutes
- Rate limiting respected (≤ 10 req/sec per source)
- Memory usage stable for large batches (1000+ businesses)
- Cache lookup time < 10ms per business

