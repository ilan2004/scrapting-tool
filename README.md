# Business Age Detection and Scoring Tool

A multi-source data aggregation system that estimates business registration dates by collecting and analyzing age signals from various online sources. The system integrates with Google Maps scraper data to enhance lead information with newness scores, confidence levels, and prioritization flags for ERP sales targeting.

## 🚀 Quick Start

```bash
# Install dependencies (one-time)
pip install -r requirements.txt

# Run the tool
python run_tool.py your_businesses.csv -o leads.csv
```

**That's it!** Your prioritized lead list will be in `leads.csv` sorted by newness score.

See **USAGE_GUIDE.md** for complete instructions.

## Features

- **Multi-Source Data Collection**: Aggregates age signals from Google Reviews, WHOIS, Wayback Machine, citation platforms, and government databases
- **Intelligent Scoring**: Calculates 0-100 newness scores using weighted averages and logarithmic decay
- **Confidence Assessment**: Assigns confidence levels (HIGH/MEDIUM/LOW/NONE) based on signal agreement
- **Prioritized Lead Lists**: Automatically flags businesses for sales targeting based on age and confidence
- **Batch Processing**: Efficiently processes large lists of businesses with parallel data collection
- **Smart Caching**: Avoids redundant scraping with configurable cache duration
- **Comprehensive Logging**: Detailed error reporting and success rate tracking

## Project Structure

```
.
├── src/
│   ├── __init__.py           # Package initialization
│   ├── models.py             # Core data models (Business, AgeSignal, ScoredBusiness, etc.)
│   ├── config.py             # Configuration settings
│   └── logging_config.py     # Logging setup
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
```bash
# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Data Models

### Business
Input data from Google Maps scraper with required fields:
- `name`: Business name
- `address`: Business address
- `googleMapsUrl`: Google Maps URL

Optional fields: `website`, `phone`, `email`, `category`, and any additional fields from the scraper.

### AgeSignal
Individual age indicators from various sources:
- `source`: Data source (GOOGLE_REVIEWS, WHOIS, WAYBACK, etc.)
- `date`: Date extracted from the source
- `confidenceWeight`: Reliability weight (0.0-1.0)
- `collectedAt`: Collection timestamp
- `metadata`: Source-specific details

### ScoredBusiness
Output data with age detection results:
- `business`: Original business record (all fields preserved)
- `newnessScore`: 0-100 score (or -1 for insufficient data)
- `confidenceLevel`: NONE/LOW/MEDIUM/HIGH
- `estimatedRegistrationDate`: Calculated registration date
- `registrationDateRange`: Estimated date range
- `priorityFlag`: PRIORITY_HIGH/MEDIUM/LOW
- `supportingEvidence`: All signals, conflicts, and source attempts

### ProcessingJob
Batch processing job tracking:
- `jobId`: Unique identifier
- `totalBusinesses`: Total count
- `processedCount`: Processed count
- `successCount`: Success count
- `failedCount`: Failure count
- `status`: PENDING/RUNNING/COMPLETED/FAILED
- `errors`: List of errors

## Configuration

All settings are defined in `src/config.py` with sensible defaults:

### Rate Limiting
- 10 requests per second per data source
- Exponential backoff for rate limit errors
- Maximum 3 retry attempts

### Timeouts
- 30 seconds for data source requests
- 15 seconds for HTTP requests

### Cache
- 30-day cache duration
- 90-day automatic invalidation
- File-based JSON storage in `.cache/` directory

### Confidence Weights
- Government: 1.0 (highest reliability)
- WHOIS: 0.8
- Reviews/Citations: 0.6
- Photos/Wayback: 0.4

### Scoring
- Score = 100 for businesses ≤ 1 month old
- Score = 0 for businesses ≥ 60 months old
- Logarithmic decay between these values
- Conflict threshold: 12 months difference

### Priority Flags
- HIGH: < 6 months OR score > 80
- MEDIUM: 6-12 months
- LOW: > 12 months
- Downgrade by one level if confidence is LOW

## Development

### Running Tests
```bash
pytest
```

### Running with Coverage
```bash
pytest --cov=src --cov-report=html
```

## License

Proprietary - All rights reserved
