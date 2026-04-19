# Requirements Document: Business Age Detection and Scoring Tool

## Introduction

This document specifies the requirements for a business age detection and scoring system that identifies newly registered companies for ERP sales targeting. The system analyzes multiple data sources to estimate business registration dates and generates prioritized lead lists, addressing the limitation that Google Maps does not provide exact business registration dates.

## Glossary

- **System**: The Business Age Detection and Scoring Tool
- **Newness_Score**: A numerical value (0-100) indicating how recently a business was likely registered, where 100 represents a very new business
- **Confidence_Level**: A categorical assessment (low/medium/high) of the reliability of the age estimation
- **Age_Signal**: A data point from a specific source that provides evidence about business age
- **Lead_Record**: A business entry containing scraped data, calculated scores, and supporting evidence
- **Google_Maps_Scraper**: The existing system that extracts business and contact details from Google Maps
- **Data_Source**: An external service or database that provides age-related information (e.g., WHOIS, Wayback Machine, review platforms)
- **Registration_Date_Range**: An estimated time period when the business was likely registered
- **Supporting_Evidence**: The collection of age signals and their values used to calculate the newness score

## Requirements

### Requirement 1: Google Maps Integration

**User Story:** As a sales operations manager, I want the system to integrate with my existing Google Maps scraper, so that I can enhance my current lead data without changing my workflow.

#### Acceptance Criteria

1. WHEN the Google_Maps_Scraper provides business data, THE System SHALL accept it as input without requiring modifications to the scraper
2. WHEN processing business data, THE System SHALL preserve all original fields from the Google_Maps_Scraper output
3. THE System SHALL append age detection results to existing business records rather than replacing them
4. WHEN the Google_Maps_Scraper output format changes, THE System SHALL handle missing optional fields gracefully

### Requirement 2: Multi-Source Data Collection

**User Story:** As a data analyst, I want the system to collect age signals from multiple sources, so that I can cross-verify business age information for accuracy.

#### Acceptance Criteria

1. WHEN analyzing a business, THE System SHALL attempt to retrieve the first Google review date
2. WHEN analyzing a business, THE System SHALL attempt to retrieve photo upload history dates
3. WHEN a business website is available, THE System SHALL perform WHOIS lookup to determine domain registration date
4. WHEN analyzing a business, THE System SHALL query local citation platforms (Yelp, Facebook, LinkedIn) for account creation dates
5. WHEN a business website is available, THE System SHALL query the Wayback Machine for first archive date
6. WHERE government registration databases are accessible, THE System SHALL query them for official registration dates
7. WHEN a data source is unavailable or returns an error, THE System SHALL continue processing with remaining sources

### Requirement 3: Age Signal Confidence Scoring

**User Story:** As a sales manager, I want each age signal to have a confidence score, so that I can understand which data sources are most reliable for each business.

#### Acceptance Criteria

1. WHEN an Age_Signal is collected, THE System SHALL assign it a confidence weight based on source reliability
2. THE System SHALL assign government registration data the highest confidence weight
3. THE System SHALL assign domain WHOIS data a high confidence weight
4. THE System SHALL assign first review dates and citation platform dates medium confidence weights
5. THE System SHALL assign photo upload dates and Wayback Machine dates lower confidence weights
6. WHEN multiple Age_Signals conflict by more than 12 months, THE System SHALL flag the business for manual review

### Requirement 4: Newness Score Calculation

**User Story:** As a sales representative, I want each business to have a newness score from 0-100, so that I can quickly identify the newest companies to target.

#### Acceptance Criteria

1. WHEN Age_Signals are collected, THE System SHALL calculate a weighted average registration date
2. WHEN calculating Newness_Score, THE System SHALL assign 100 to businesses registered within the last month
3. WHEN calculating Newness_Score, THE System SHALL assign 0 to businesses registered more than 5 years ago
4. THE System SHALL use a logarithmic decay function to calculate scores between 0 and 100 based on estimated age
5. WHEN no Age_Signals are available, THE System SHALL assign a Newness_Score of -1 to indicate insufficient data

### Requirement 5: Confidence Level Assessment

**User Story:** As a sales operations manager, I want to know the confidence level of each age estimation, so that I can prioritize leads with reliable data.

#### Acceptance Criteria

1. WHEN 3 or more Age_Signals are available and agree within 6 months, THE System SHALL assign a Confidence_Level of high
2. WHEN 2 Age_Signals are available and agree within 12 months, THE System SHALL assign a Confidence_Level of medium
3. WHEN only 1 Age_Signal is available, THE System SHALL assign a Confidence_Level of low
4. WHEN Age_Signals conflict by more than 12 months, THE System SHALL assign a Confidence_Level of low
5. WHEN no Age_Signals are available, THE System SHALL assign a Confidence_Level of none

### Requirement 6: Registration Date Range Estimation

**User Story:** As a sales analyst, I want to see an estimated registration date range for each business, so that I can understand the uncertainty in the age estimation.

#### Acceptance Criteria

1. WHEN Age_Signals are available, THE System SHALL calculate the earliest and latest plausible registration dates
2. THE System SHALL set the Registration_Date_Range start as the earliest Age_Signal minus 3 months
3. THE System SHALL set the Registration_Date_Range end as the latest Age_Signal plus 3 months
4. WHEN Confidence_Level is high, THE System SHALL narrow the Registration_Date_Range to plus/minus 1 month
5. WHEN no Age_Signals are available, THE System SHALL set Registration_Date_Range to null

### Requirement 7: Supporting Evidence Documentation

**User Story:** As a sales representative, I want to see which data sources contributed to the age estimation, so that I can verify the information during sales calls.

#### Acceptance Criteria

1. WHEN generating a Lead_Record, THE System SHALL include all collected Age_Signals with their values and sources
2. WHEN an Age_Signal is unavailable, THE System SHALL document which sources were attempted and failed
3. THE System SHALL include timestamps indicating when each Age_Signal was collected
4. THE System SHALL include the confidence weight assigned to each Age_Signal
5. WHEN Age_Signals conflict, THE System SHALL highlight the conflicting values in the Supporting_Evidence

### Requirement 8: Target Business Identification

**User Story:** As a sales manager, I want to automatically identify businesses registered in the last 6-12 months, so that I can focus my team's efforts on the most promising leads.

#### Acceptance Criteria

1. THE System SHALL flag businesses with estimated registration dates within the last 6 months as "Priority_High"
2. THE System SHALL flag businesses with estimated registration dates between 6-12 months as "Priority_Medium"
3. THE System SHALL flag businesses with estimated registration dates older than 12 months as "Priority_Low"
4. WHEN Confidence_Level is low, THE System SHALL downgrade the priority flag by one level
5. WHEN Newness_Score is above 80, THE System SHALL flag the business as "Priority_High" regardless of Confidence_Level

### Requirement 9: Prioritized Lead List Generation

**User Story:** As a sales operations manager, I want the system to generate a prioritized lead list, so that my team can efficiently target the newest businesses.

#### Acceptance Criteria

1. THE System SHALL sort Lead_Records by Newness_Score in descending order
2. WHEN Newness_Scores are equal, THE System SHALL sort by Confidence_Level (high, medium, low)
3. THE System SHALL include all fields from the original Google_Maps_Scraper data in the output
4. THE System SHALL include Newness_Score, Confidence_Level, Registration_Date_Range, and Supporting_Evidence in the output
5. THE System SHALL export the prioritized lead list in CSV format

### Requirement 10: Missing Data Handling

**User Story:** As a data analyst, I want the system to handle missing data gracefully, so that partial information is still useful for lead prioritization.

#### Acceptance Criteria

1. WHEN a business has no website, THE System SHALL skip domain-based Age_Signals and continue processing
2. WHEN a Data_Source returns an error, THE System SHALL log the error and continue with remaining sources
3. WHEN a Data_Source times out after 30 seconds, THE System SHALL skip that source and continue processing
4. THE System SHALL process businesses with at least one successful Age_Signal
5. WHEN all Data_Sources fail, THE System SHALL include the business in the output with Newness_Score of -1

### Requirement 11: Rate Limiting and Ethical Scraping

**User Story:** As a system administrator, I want the system to respect rate limits and scraping ethics, so that we avoid being blocked by data sources.

#### Acceptance Criteria

1. WHEN querying external Data_Sources, THE System SHALL implement rate limiting to avoid exceeding 10 requests per second per source
2. THE System SHALL include appropriate delays between requests to the same Data_Source
3. THE System SHALL respect robots.txt directives for web scraping operations
4. WHEN a Data_Source returns a rate limit error (HTTP 429), THE System SHALL implement exponential backoff
5. THE System SHALL include a user-agent string identifying the System and contact information

### Requirement 12: Data Freshness and Caching

**User Story:** As a sales operations manager, I want to avoid re-scraping the same businesses repeatedly, so that I can reduce processing time and respect data source limits.

#### Acceptance Criteria

1. WHEN a business has been analyzed within the last 30 days, THE System SHALL use cached Age_Signals instead of re-scraping
2. THE System SHALL store cached Age_Signals with timestamps indicating when they were collected
3. WHEN a user explicitly requests a refresh, THE System SHALL bypass the cache and re-scrape all Age_Signals
4. THE System SHALL automatically invalidate cached data older than 90 days
5. WHEN cached data is used, THE System SHALL indicate this in the Supporting_Evidence

### Requirement 13: Batch Processing

**User Story:** As a sales operations manager, I want to process large lists of businesses efficiently, so that I can analyze hundreds of leads in a reasonable timeframe.

#### Acceptance Criteria

1. THE System SHALL accept batch input of multiple businesses from the Google_Maps_Scraper
2. WHEN processing batches, THE System SHALL process businesses in parallel up to a configurable concurrency limit
3. THE System SHALL provide progress updates showing percentage of businesses processed
4. WHEN a business fails processing, THE System SHALL continue with remaining businesses and report failures at the end
5. THE System SHALL complete processing of 100 businesses within 30 minutes on average

### Requirement 14: Error Reporting and Logging

**User Story:** As a system administrator, I want detailed error logs, so that I can troubleshoot issues and improve data collection reliability.

#### Acceptance Criteria

1. WHEN a Data_Source fails, THE System SHALL log the error with timestamp, business identifier, source name, and error details
2. THE System SHALL generate a summary report showing success rates for each Data_Source
3. WHEN processing completes, THE System SHALL report the number of businesses processed, successful, and failed
4. THE System SHALL log all HTTP requests and responses for debugging purposes
5. WHEN Confidence_Level is low due to conflicting signals, THE System SHALL log the conflicting values for review
