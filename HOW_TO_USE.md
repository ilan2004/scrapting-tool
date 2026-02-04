# How to Use - 3 Simple Steps

## Step 1: Install Dependencies (First Time Only)

Open your terminal in this folder and run:

```bash
pip install -r requirements.txt
```

Wait for installation to complete (~1-2 minutes).

## Step 2: Prepare Your Data

You need a CSV file with your business data. The CSV must have these columns:
- `name` - Business name
- `address` - Full address
- `googleMapsUrl` - Google Maps link
- `website` - Website URL (optional but helps a lot)

**I've created a sample file for you:** `sample_input.csv`

## Step 3: Run the Tool

```bash
python src/cli.py sample_input.csv -o my_leads.csv
```

That's it! The tool will:
- ✅ Check 6 different data sources for each business
- ✅ Calculate how new each business is (0-100 score)
- ✅ Sort businesses by newness (newest first)
- ✅ Save results to `my_leads.csv`
- ✅ Create a summary report in `summary_report.json`

## What You Get

### Output File: `my_leads.csv`

Opens in Excel/Google Sheets with these key columns:

| Column | What It Means |
|--------|---------------|
| **newnessScore** | 0-100 score (100 = brand new, 0 = old) |
| **priorityFlag** | PRIORITY_HIGH = Best leads to target |
| **confidenceLevel** | HIGH = Very reliable data |
| **estimatedRegistrationDate** | When business likely started |

**Businesses are automatically sorted** - newest and best leads at the top!

### Summary Report: `summary_report.json`

Shows overall statistics:
- How many businesses processed
- Success rate
- How many HIGH priority leads found

## Real Usage with Your Data

Once you've tested with the sample, use your own Google Maps data:

```bash
python src/cli.py YOUR_FILE.csv -o leads.csv
```

Replace `YOUR_FILE.csv` with your actual CSV file from the Google Maps scraper.

## Common Commands

```bash
# Basic usage
python src/cli.py input.csv -o output.csv

# Force fresh data (ignore cache)
python src/cli.py input.csv -o output.csv --refresh

# Process faster (more parallel requests)
python src/cli.py input.csv -o output.csv --concurrency 10

# Custom report location
python src/cli.py input.csv -o leads.csv --report my_report.json
```

## Understanding the Scores

### Newness Score (0-100)
- **90-100**: Less than 1 month old → 🔥 HOT LEAD!
- **70-89**: 1-6 months old → Great lead
- **50-69**: 6-12 months old → Good lead
- **0-49**: Over 1 year old → Lower priority
- **-1**: Not enough data found

### Priority Flags
- **PRIORITY_HIGH**: Less than 6 months old OR score above 80
- **PRIORITY_MEDIUM**: 6-12 months old
- **PRIORITY_LOW**: Over 12 months old

### Confidence Levels
- **HIGH**: 3+ data sources agree → Very reliable
- **MEDIUM**: 2 data sources agree → Reliable
- **LOW**: Only 1 source or conflicting data → Less reliable
- **NONE**: No data found

## Tips

1. **Start small**: Test with 5-10 businesses first
2. **Include websites**: Businesses with websites get better scores
3. **First run is slow**: ~20-30 min for 100 businesses (checks all sources)
4. **Second run is fast**: Uses cache, processes in seconds
5. **Focus on HIGH priority**: These are your best leads

## Example Workflow

1. Export businesses from Google Maps scraper → `businesses.csv`
2. Run: `python src/cli.py businesses.csv -o leads.csv`
3. Open `leads.csv` in Excel
4. Filter for `PRIORITY_HIGH` businesses
5. Sort by `newnessScore` (highest first)
6. Start calling the top businesses!

## Need More Help?

- See `QUICKSTART.md` for detailed guide
- See `README.md` for technical details
- Check `.kiro/specs/business-age-detection/requirements.md` for what the tool does

## Quick Test Right Now

Try it with the sample data:

```bash
python src/cli.py sample_input.csv -o test_output.csv
```

Then open `test_output.csv` to see the results!
