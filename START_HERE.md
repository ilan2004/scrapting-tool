# 👋 Start Here - Business Age Detection Tool

## What You Have

A tool that finds the NEWEST businesses from your Google Maps data - perfect for targeting ERP sales to companies that just started.

## How to Use (3 Steps)

### Step 1: Make Sure Dependencies Are Installed

```bash
pip install -r requirements.txt
```

(You only need to do this once)

### Step 2: Get Your Google Maps Data

Export your Google Maps scraper data to a CSV file. It needs these columns:
- `name` - Business name
- `address` - Business address  
- `googleMapsUrl` - Google Maps link
- `website` - Website (optional but helps)

### Step 3: Run the Tool

```bash
python run_tool.py your_file.csv -o leads.csv
```

## What You Get

A file called `leads.csv` with all your businesses sorted by how new they are:

- **newnessScore** (0-100): 100 = brand new, 0 = old
- **priorityFlag**: HIGH = call first, MEDIUM = call second, LOW = call last
- **confidenceLevel**: HIGH = very reliable, MEDIUM = reliable, LOW = less reliable

## Example

```bash
# You have: businesses.csv (from Google Maps scraper)
python run_tool.py businesses.csv -o prioritized_leads.csv

# You get: prioritized_leads.csv (sorted by newness, newest first)
```

Open `prioritized_leads.csv` in Excel and start calling the businesses at the top!

## Tips

1. **Focus on PRIORITY_HIGH** - These are less than 6 months old
2. **Look for scores > 80** - These are very new businesses
3. **Trust HIGH confidence** - These have reliable data
4. **First run is slow** (~20-30 min for 100 businesses) - checks all sources
5. **Second run is fast** (< 1 minute) - uses cached data

## Common Options

```bash
# Get fresh data (ignore cache)
python run_tool.py input.csv -o output.csv --refresh

# Process faster
python run_tool.py input.csv -o output.csv --concurrency 10
```

## Need More Help?

- **USAGE_GUIDE.md** - Complete usage instructions
- **QUICKSTART.md** - Detailed guide
- **HOW_TO_USE.md** - Simple 3-step guide
- **README.md** - Technical overview

## What the Tool Does Behind the Scenes

Checks 6 different sources for each business:
1. Google Reviews (when was first review?)
2. Google Photos (when was first photo?)
3. WHOIS (when was domain registered?)
4. Yelp/Facebook/LinkedIn (when were accounts created?)
5. Wayback Machine (when was website first archived?)
6. Government databases (when was business registered?)

Then combines all this data to calculate how new each business is.

## Expected Behavior

You'll see messages like:
- "Scraping failed - Source: GOVERNMENT" → NORMAL! Not all businesses are in government DBs
- "Request failed for Yelp: 403 Forbidden" → NORMAL! Yelp blocks automated requests
- "No reviews found" → NORMAL! New businesses might not have reviews yet

**The tool is designed to handle failures gracefully!** Even if some sources fail, it works with the successful ones.

## Ready?

```bash
python run_tool.py your_businesses.csv -o leads.csv
```

Then open `leads.csv` and start calling the businesses at the top! 🚀

## Step 3: Generate PDF Report 📄

```bash
python generate_pdf_report.py leads.csv -o leads_report.pdf
```

**What you get:**
- Professional PDF with executive summary
- Priority distribution charts
- Top priority leads highlighted
- Complete lead list with color-coding
- Ready to print or share with team

---

**Questions?** Check the other documentation files or the spec in `.kiro/specs/business-age-detection/`
