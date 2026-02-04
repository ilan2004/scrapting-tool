# Quick Start Guide - Business Age Detection Tool

## What This Tool Does

Takes your Google Maps business data and identifies which businesses are newly registered - perfect for targeting ERP sales to companies that just started.

## Setup (One-Time)

### 1. Install Python Dependencies

```bash
# Windows
setup_env.bat

# Or manually:
pip install -r requirements.txt
```

### 2. Prepare Your Input CSV

Your Google Maps scraper CSV needs these columns:
- `name` - Business name (required)
- `address` - Business address (required)
- `googleMapsUrl` - Google Maps URL (required)
- `website` - Business website (optional but recommended)
- `phone` - Phone number (optional)
- `email` - Email (optional)
- `category` - Business category (optional)

**Example CSV:**
```csv
name,address,googleMapsUrl,website,phone,email,category
"Tech Startup Inc","123 Main St, San Francisco, CA","https://maps.google.com/?cid=123456","https://techstartup.com","555-1234","info@techstartup.com","Software"
"New Restaurant","456 Oak Ave, Austin, TX","https://maps.google.com/?cid=789012","https://newrestaurant.com","555-5678","","Restaurant"
```

## Usage

### Basic Command

```bash
python src/cli.py your_businesses.csv -o leads.csv
```

This will:
1. Read businesses from `your_businesses.csv`
2. Check 6 data sources for age signals
3. Calculate newness scores (0-100)
4. Generate prioritized lead list in `leads.csv`
5. Create summary report in `summary_report.json`

### Advanced Options

```bash
# Bypass cache and get fresh data
python src/cli.py input.csv -o output.csv --refresh

# Process faster with more parallel requests
python src/cli.py input.csv -o output.csv --concurrency 10

# Custom output locations
python src/cli.py input.csv -o my_leads.csv --report my_report.json
```

## Understanding the Output

### Output CSV Columns

Your output CSV includes everything from input PLUS:

- **newnessScore** (0-100): How new the business is
  - 100 = ≤1 month old (HOTTEST LEADS!)
  - 80-99 = 1-3 months old
  - 50-79 = 3-12 months old
  - 0-49 = 12+ months old
  - -1 = Insufficient data

- **confidenceLevel**: How reliable the score is
  - HIGH = 3+ sources agree
  - MEDIUM = 2 sources agree
  - LOW = 1 source or conflicting data
  - NONE = No data found

- **priorityFlag**: Sales priority
  - PRIORITY_HIGH = <6 months old OR score >80
  - PRIORITY_MEDIUM = 6-12 months old
  - PRIORITY_LOW = >12 months old

- **estimatedRegistrationDate**: Best guess when business started
- **registrationDateRange**: Date range (earliest to latest)

### Summary Report

The JSON report shows:
```json
{
  "total_businesses": 100,
  "successful": 95,
  "failed": 5,
  "success_rate": 95.0,
  "confidence_distribution": {
    "HIGH": 60,
    "MEDIUM": 25,
    "LOW": 10,
    "NONE": 5
  },
  "priority_distribution": {
    "PRIORITY_HIGH": 30,
    "PRIORITY_MEDIUM": 40,
    "PRIORITY_LOW": 25
  }
}
```

## Data Sources Checked

The tool automatically checks:
1. **Google Reviews** - First review date (weight: 0.6)
2. **Google Photos** - Earliest photo date (weight: 0.4)
3. **WHOIS** - Domain registration (weight: 0.8)
4. **Citations** - Yelp, Facebook, LinkedIn (weight: 0.6)
5. **Wayback Machine** - First website archive (weight: 0.4)
6. **Government DBs** - Business registration (weight: 1.0)

## Workflow Example

### Step 1: Export from Google Maps Scraper
Save your scraped businesses as `businesses.csv`

### Step 2: Run Age Detection
```bash
python src/cli.py businesses.csv -o prioritized_leads.csv
```

### Step 3: Review Results
Open `prioritized_leads.csv` - businesses are sorted by:
1. Newness score (highest first)
2. Confidence level (HIGH → MEDIUM → LOW)
3. Business name (alphabetical)

### Step 4: Target Your Sales
Focus on:
- **PRIORITY_HIGH** businesses first (newest, best leads)
- **HIGH confidence** scores (most reliable data)
- Businesses with scores >80 (very new)

## Performance & Caching

### First Run
- Processes ~100 businesses in 20-30 minutes
- Checks all 6 data sources per business
- Respects rate limits (10 req/sec per source)

### Subsequent Runs
- Uses cached data (30-day freshness)
- Processes same 100 businesses in <1 minute
- Use `--refresh` flag to force re-scraping

### Cache Location
- Stored in `.cache/` directory
- Auto-invalidates after 90 days
- Delete `.cache/` folder to clear all cache

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### "File not found" error
Make sure your CSV path is correct:
```bash
python src/cli.py "C:\path\to\your\file.csv" -o output.csv
```

### Slow processing
Increase concurrency (but respect rate limits):
```bash
python src/cli.py input.csv -o output.csv --concurrency 8
```

### No data for some businesses
- Normal! Not all businesses have online presence
- Check `confidenceLevel` column
- Businesses without websites get fewer signals

## Tips for Best Results

1. **Include website URLs** - Enables WHOIS and Wayback checks (highest weights)
2. **Use complete addresses** - Helps with citation matching
3. **Run during off-peak hours** - Faster response from data sources
4. **Start with small batches** - Test with 10-20 businesses first
5. **Review confidence levels** - Focus on HIGH/MEDIUM confidence leads

## Next Steps

1. Run the tool on your Google Maps data
2. Sort output by `newnessScore` (descending)
3. Filter for `PRIORITY_HIGH` businesses
4. Focus sales efforts on businesses <6 months old
5. Re-run monthly with `--refresh` to find new businesses

## Need Help?

Check the full documentation:
- `README.md` - Complete system overview
- `IMPLEMENTATION_COMPLETE.md` - Technical details
- `.kiro/specs/business-age-detection/requirements.md` - Feature requirements
