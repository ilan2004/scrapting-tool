# Business Age Detection Tool - Usage Guide

## ✅ Tool is Ready!

Your Business Age Detection tool is installed and working. Here's how to use it:

## Quick Start

### Step 1: Prepare Your CSV

Export your Google Maps scraper data to CSV with these columns:
- `name` - Business name (required)
- `address` - Full address (required)
- `googleMapsUrl` - Google Maps link (required)
- `website` - Website URL (optional but helps a lot!)

### Step 2: Run the Tool

```bash
python run_tool.py your_businesses.csv -o leads.csv
```

That's it! The tool will:
- Check 6 data sources for each business
- Calculate newness scores (0-100)
- Generate prioritized lead list
- Save results to `leads.csv`

## Command Options

```bash
# Basic usage
python run_tool.py input.csv -o output.csv

# Force fresh data (bypass cache)
python run_tool.py input.csv -o output.csv --refresh

# Process faster (more parallel requests)
python run_tool.py input.csv -o output.csv --concurrency 10

# Custom report location
python run_tool.py input.csv -o leads.csv --report my_report.json
```

## Understanding Your Results

### Output CSV Columns

Your `leads.csv` will have all your original columns PLUS:

| Column | What It Means | How to Use |
|--------|---------------|------------|
| **newnessScore** | 0-100 (100 = brand new) | Focus on scores >80 |
| **priorityFlag** | HIGH/MEDIUM/LOW | Call HIGH priority first |
| **confidenceLevel** | HIGH/MEDIUM/LOW/NONE | Trust HIGH confidence more |
| **estimatedRegistrationDate** | When business started | Filter by date |
| **registrationDateRange** | Date range estimate | Shows uncertainty |

### Priority Flags

- **PRIORITY_HIGH** = Less than 6 months old OR score >80 → 🔥 CALL THESE FIRST!
- **PRIORITY_MEDIUM** = 6-12 months old → Good leads
- **PRIORITY_LOW** = Over 12 months old → Lower priority

### Newness Scores

- **90-100**: Less than 1 month old → HOT LEAD!
- **70-89**: 1-6 months old → Great lead
- **50-69**: 6-12 months old → Good lead
- **0-49**: Over 1 year old → Lower priority
- **-1**: Not enough data found

## What the Tool Does

The tool checks these 6 sources automatically:

1. **Google Reviews** - First review date
2. **Google Photos** - Earliest photo date
3. **WHOIS** - Domain registration (if website exists)
4. **Yelp/Facebook/LinkedIn** - Account creation dates
5. **Wayback Machine** - First website archive
6. **Government DBs** - Business registration

## Expected Behavior

### Normal Messages You'll See:

```
Scraping failed - Source: GOVERNMENT, Business: XYZ Corp
```
→ This is NORMAL! Not all businesses are in government databases.

```
Request failed for https://www.yelp.com/... 403 Forbidden
```
→ This is NORMAL! Yelp/Facebook block automated requests. The tool tries other sources.

```
No reviews found on Google Maps page
```
→ This is NORMAL! New businesses might not have reviews yet.

### The tool is designed to handle failures gracefully!

Even if 4 out of 6 sources fail, the tool still works with the 2 successful sources.

## Performance

- **First run**: ~20-30 minutes for 100 businesses (checks all sources)
- **Cached runs**: <1 minute for same businesses (uses 30-day cache)
- **Cache location**: `.cache/` folder (auto-created)

## Tips for Best Results

1. **Include website URLs** - Businesses with websites get better scores (WHOIS has high weight)
2. **Use real Google Maps URLs** - The tool extracts data from these pages
3. **Start small** - Test with 10-20 businesses first
4. **Check confidence levels** - Focus on HIGH/MEDIUM confidence leads
5. **Re-run monthly** - Use `--refresh` flag to get fresh data

## Workflow Example

### 1. Export from Google Maps Scraper
Save as `my_businesses.csv`

### 2. Run Age Detection
```bash
python run_tool.py my_businesses.csv -o prioritized_leads.csv
```

### 3. Open Results in Excel
- Sort by `newnessScore` (highest first)
- Filter for `PRIORITY_HIGH`
- Filter for `confidenceLevel` = HIGH or MEDIUM

### 4. Start Calling!
Focus on businesses with:
- Score >80
- PRIORITY_HIGH flag
- HIGH confidence level

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### "File not found" error
Check your CSV path:
```bash
python run_tool.py "C:\full\path\to\file.csv" -o output.csv
```

### All businesses show score = -1
- Check that your CSV has valid `googleMapsUrl` column
- Make sure URLs are real Google Maps links
- Try with `--refresh` flag

### Tool is slow
- Normal for first run (checks all sources)
- Increase concurrency: `--concurrency 10`
- Second run will be much faster (uses cache)

## Data Sources & Weights

The tool assigns different confidence weights to each source:

| Source | Weight | Why |
|--------|--------|-----|
| Government DBs | 1.0 | Most reliable |
| WHOIS | 0.8 | Very reliable for websites |
| Reviews/Citations | 0.6 | Fairly reliable |
| Photos/Wayback | 0.4 | Less reliable |

The final score is a weighted average of all found signals.

## Cache Management

### Cache Location
`.cache/` folder in your project directory

### Cache Duration
- Fresh for 30 days
- Auto-deleted after 90 days

### Clear Cache
Delete the `.cache/` folder or use `--refresh` flag

### Bypass Cache
```bash
python run_tool.py input.csv -o output.csv --refresh
```

## Output Files

### 1. Lead List CSV (`leads.csv`)
- All your original business data
- Plus age detection results
- Sorted by newness score (highest first)

### 2. Summary Report (`summary_report.json`)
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

## Real-World Example

Input CSV (from Google Maps scraper):
```csv
name,address,googleMapsUrl,website
"New Tech Startup","123 Main St","https://maps.google.com/?cid=123","https://newtech.com"
```

Output CSV (after processing):
```csv
name,address,googleMapsUrl,website,newnessScore,priorityFlag,confidenceLevel,estimatedRegistrationDate
"New Tech Startup","123 Main St","https://maps.google.com/?cid=123","https://newtech.com",95.2,PRIORITY_HIGH,HIGH,2024-12-15
```

## Next Steps

1. Export your Google Maps data to CSV
2. Run: `python run_tool.py your_file.csv -o leads.csv`
3. Open `leads.csv` in Excel
4. Sort by `newnessScore` (descending)
5. Start calling PRIORITY_HIGH businesses!

## Need More Help?

- See `QUICKSTART.md` for detailed setup
- See `README.md` for technical details
- Check `.kiro/specs/business-age-detection/requirements.md` for full feature list

---

**Ready to find your newest leads? Run the tool now!** 🚀
