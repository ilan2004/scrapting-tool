# Complete Workflow - From Google Maps to Prioritized Leads

This guide covers EVERYTHING from start to finish.

---

## 📋 Table of Contents

1. [Getting Google Maps Data](#step-1-getting-google-maps-data)
2. [Setting Up the Age Detection Tool](#step-2-setting-up-the-age-detection-tool)
3. [Running the Age Detection Tool](#step-3-running-the-age-detection-tool)
4. [Understanding Your Results](#step-4-understanding-your-results)
5. [Using Results for Sales](#step-5-using-results-for-sales)
6. [Troubleshooting](#troubleshooting)

---

## STEP 1: Getting Google Maps Data

You mentioned you already have a Google Maps scraper. Here's how to use it:

### Option A: Using Your Chrome Extension (google maps scraper - 3.3.4)

1. **Install the Extension**
   - You have the extension in folder: `google maps scraper - 3.3.4/Installation file/`
   - Open Chrome
   - Go to `chrome://extensions/`
   - Enable "Developer mode" (top right)
   - Click "Load unpacked"
   - Select the folder: `google maps scraper - 3.3.4/Installation file/`

2. **Search for Businesses**
   - Go to Google Maps (https://maps.google.com)
   - Search for your target businesses, for example:
     - "software companies in San Francisco"
     - "restaurants in New York"
     - "consulting firms in Boston"
     - "manufacturing companies in Texas"

3. **Scrape the Results**
   - Click the extension icon in Chrome
   - Click "Start Scraping" or similar button
   - Wait for it to collect all business data
   - The extension will scroll through results automatically

4. **Export to CSV**
   - Click "Export" or "Download CSV" button in the extension
   - Save the file (e.g., `businesses.csv`)
   - Make sure it includes these columns:
     - `name` - Business name
     - `address` - Full address
     - `googleMapsUrl` - Google Maps link
     - `website` - Website URL (if available)
     - `phone` - Phone number (optional)
     - `email` - Email (optional)

### Option B: Manual Google Maps Export (If Extension Doesn't Work)

1. **Search Google Maps**
   - Go to https://maps.google.com
   - Search for your target businesses

2. **Collect Data Manually**
   - Click on each business
   - Copy the information to a spreadsheet:
     - Business name
     - Full address
     - Google Maps URL (from browser address bar)
     - Website (if shown)
     - Phone, email, category

3. **Save as CSV**
   - In Excel/Google Sheets: File → Save As → CSV
   - Name it `businesses.csv`

### What Your CSV Should Look Like

```csv
name,address,googleMapsUrl,website,phone,email,category
"Tech Startup Inc","123 Main St, San Francisco, CA 94102","https://maps.google.com/?cid=1234567890","https://techstartup.com","415-555-0100","info@techstartup.com","Software"
"New Restaurant","456 Oak Ave, Austin, TX 78701","https://maps.google.com/?cid=9876543210","https://newrestaurant.com","512-555-0200","contact@newrestaurant.com","Restaurant"
"Consulting Firm","789 Business Blvd, Boston, MA 02101","https://maps.google.com/?cid=5555555555","https://consultingfirm.com","617-555-0300","","Consulting"
```

**Important Notes:**
- ✅ `name`, `address`, `googleMapsUrl` are REQUIRED
- ✅ `website` is optional but HIGHLY RECOMMENDED (helps get better age data)
- ✅ Other fields are optional
- ✅ Use quotes around text with commas
- ✅ Save as UTF-8 encoding

---

## STEP 2: Setting Up the Age Detection Tool

### 2.1: Check Python Installation

Open Command Prompt (Windows) or Terminal (Mac/Linux):

```bash
python --version
```

You should see: `Python 3.9.13` or similar (3.9+ required)

If not installed:
- Windows: Download from https://www.python.org/downloads/
- Mac: `brew install python3`
- Linux: `sudo apt install python3`

### 2.2: Navigate to Tool Directory

```bash
cd "E:\Scraping tool"
```

(Replace with your actual path)

### 2.3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- pydantic (data validation)
- requests (HTTP requests)
- beautifulsoup4 (HTML parsing)
- aiohttp (async requests)
- python-dateutil (date handling)
- pytest (testing)
- hypothesis (property testing)

**Wait for installation to complete** (~2-3 minutes)

You should see:
```
Successfully installed pydantic-2.7.4 requests-2.32.4 ...
```

### 2.4: Verify Installation

```bash
python run_tool.py --help
```

You should see:
```
usage: run_tool.py [-h] [-o OUTPUT] [--refresh] [--concurrency CONCURRENCY] [--report REPORT] input_csv

Business Age Detection and Scoring Tool
...
```

✅ If you see this, you're ready to go!

---

## STEP 3: Running the Age Detection Tool

### 3.1: Basic Run

```bash
python run_tool.py businesses.csv -o prioritized_leads.csv
```

Replace `businesses.csv` with your actual filename.

### 3.2: What Happens During Processing

You'll see output like:

```
Loading configuration...
Initializing detector...
Loading businesses from businesses.csv...
Loaded 50 businesses
Processing businesses...
```

Then you'll see messages for each business:
- ✅ "Using cached signals" - Found in cache (fast!)
- ✅ "Collecting fresh signals" - Checking data sources (slower)
- ⚠️ "Scraping failed - Source: GOVERNMENT" - Normal! Not all sources work for all businesses
- ⚠️ "Request failed for Yelp: 403 Forbidden" - Normal! Some sites block automated requests
- ⚠️ "No reviews found" - Normal! New businesses might not have reviews

**Don't worry about error messages!** The tool is designed to work even when some sources fail.

### 3.3: Processing Time

- **First run**: 20-30 minutes for 100 businesses
  - Checks all 6 data sources
  - Respects rate limits (10 req/sec per source)
  - Retries on failures

- **Second run**: < 1 minute for same businesses
  - Uses cached data (30-day freshness)
  - Much faster!

### 3.4: When Processing Completes

You'll see:

```
============================================================
Processing Complete!
============================================================
Total businesses: 50
Successful: 45
Failed: 5
Success rate: 90.0%

Output files:
  - Lead list: prioritized_leads.csv
  - Summary report: summary_report.json
============================================================
```

---

## STEP 4: Understanding Your Results

### 4.1: Open the Output CSV

Open `prioritized_leads.csv` in Excel or Google Sheets.

### 4.2: Key Columns to Look At

| Column | What It Means | How to Use |
|--------|---------------|------------|
| **name** | Business name | Original data |
| **address** | Business address | Original data |
| **website** | Business website | Original data |
| **newnessScore** | 0-100 score | **Focus on 80+** |
| **priorityFlag** | HIGH/MEDIUM/LOW | **Call HIGH first** |
| **confidenceLevel** | HIGH/MEDIUM/LOW/NONE | **Trust HIGH/MEDIUM** |
| **estimatedRegistrationDate** | Date business started | Filter by date |
| **registrationDateRange** | Date range | Shows uncertainty |

### 4.3: Understanding Newness Scores

| Score | Age | What to Do |
|-------|-----|------------|
| **90-100** | < 1 month old | 🔥 CALL IMMEDIATELY! |
| **80-89** | 1-3 months old | 🔥 High priority |
| **70-79** | 3-6 months old | ✅ Good lead |
| **50-69** | 6-12 months old | ✅ Decent lead |
| **0-49** | 12+ months old | ⚠️ Lower priority |
| **-1** | Unknown | ❌ Not enough data |

### 4.4: Understanding Priority Flags

- **PRIORITY_HIGH** 🔥
  - Less than 6 months old OR score > 80
  - **Action**: Call these first!
  
- **PRIORITY_MEDIUM** ✅
  - 6-12 months old
  - **Action**: Call these second
  
- **PRIORITY_LOW** ⚠️
  - Over 12 months old
  - **Action**: Call these last

### 4.5: Understanding Confidence Levels

- **HIGH** ✅
  - 3+ data sources agree
  - Signals within 6 months of each other
  - **Very reliable data**

- **MEDIUM** ✅
  - 2 data sources agree
  - Signals within 12 months of each other
  - **Reliable data**

- **LOW** ⚠️
  - Only 1 data source
  - OR conflicting data (sources disagree by >12 months)
  - **Less reliable, verify manually**

- **NONE** ❌
  - No data found
  - **Skip or research manually**

### 4.6: Summary Report

Open `summary_report.json` to see overall statistics:

```json
{
  "total_businesses": 50,
  "successful": 45,
  "failed": 5,
  "success_rate": 90.0,
  "confidence_distribution": {
    "HIGH": 25,
    "MEDIUM": 15,
    "LOW": 5,
    "NONE": 5
  },
  "priority_distribution": {
    "PRIORITY_HIGH": 15,
    "PRIORITY_MEDIUM": 20,
    "PRIORITY_LOW": 10
  }
}
```

This tells you:
- How many businesses were processed successfully
- How many have high-quality data
- How many are high-priority leads

---

## STEP 4.5: Generate Professional PDF Report 📄

After getting your CSV results, create a professional PDF report:

### 4.5.1: Generate the PDF

```bash
python generate_pdf_report.py prioritized_leads.csv -o leads_report.pdf
```

**What you get:**
```
============================================================
PDF REPORT GENERATOR
============================================================

Input: prioritized_leads.csv
Output: leads_report.pdf
Loading data from prioritized_leads.csv...
✅ Loaded 100 leads

Generating PDF report...
✅ PDF report generated: leads_report.pdf

============================================================
SUCCESS!
============================================================
✅ PDF report created: leads_report.pdf
✅ Total leads: 100
✅ HIGH priority: 25
✅ Average score: 67.5
============================================================
```

### 4.5.2: What's in the PDF Report

The PDF includes:

1. **Executive Summary**
   - Total leads count
   - Average newness score
   - HIGH priority count
   - HIGH confidence count

2. **Priority Distribution Table**
   - 🔥 HIGH priority count and percentage
   - ✅ MEDIUM priority count and percentage
   - ⚠️ LOW priority count and percentage

3. **Top Priority Leads Section**
   - Shows leads with score > 80
   - Highlighted in yellow
   - Includes name, score, priority, confidence, phone

4. **Complete Lead List**
   - All leads sorted by newness score
   - Color-coded by priority
   - Paginated (10 leads per page)
   - Professional styling

### 4.5.3: PDF Report Benefits

✅ **Professional presentation** - Share with team or management
✅ **Easy to print** - Take to meetings or sales calls
✅ **Visual overview** - See priority distribution at a glance
✅ **Highlighted priorities** - Top leads stand out
✅ **No Excel needed** - Anyone can view the PDF

### 4.5.4: Custom Output Name

```bash
# Custom filename
python generate_pdf_report.py leads.csv -o january_2026_leads.pdf

# Different input/output
python generate_pdf_report.py restaurants.csv -o restaurant_leads.pdf
```

### 4.5.5: Use Cases

- 📊 **Team meetings** - Print and distribute
- 📧 **Email reports** - Send to stakeholders
- 📱 **Mobile viewing** - Easy to read on phone
- 🖨️ **Sales calls** - Print top leads for field team
- 📈 **Progress tracking** - Compare monthly reports

---

## STEP 5: Using Results for Sales

### 5.1: Filter and Sort in Excel

1. **Open** `prioritized_leads.csv` in Excel

2. **Apply Filters**
   - Click on header row
   - Data → Filter
   - Filter `priorityFlag` = "PRIORITY_HIGH"
   - Filter `confidenceLevel` = "HIGH" or "MEDIUM"
   - Filter `newnessScore` >= 80

3. **Sort**
   - Sort by `newnessScore` (highest to lowest)
   - Then by `confidenceLevel` (HIGH → MEDIUM → LOW)

### 5.2: Create Your Call List

Top businesses to call:
1. **PRIORITY_HIGH + HIGH confidence + Score 90+** → Call TODAY
2. **PRIORITY_HIGH + MEDIUM confidence + Score 80+** → Call this week
3. **PRIORITY_MEDIUM + HIGH confidence** → Call next week

### 5.3: Sales Script Tips

When calling these new businesses:

**Opening:**
> "Hi, I'm calling from [Your Company]. I noticed you recently started [Business Name] - congratulations! We specialize in helping new businesses like yours with [ERP/your service]."

**Why it works:**
- Shows you did research
- Acknowledges they're new
- Positions you as helping new businesses

**Key points:**
- Mention their recent start date (from `estimatedRegistrationDate`)
- Emphasize solutions for growing businesses
- Offer "new business" discounts or packages

### 5.4: Track Your Results

Add columns to your CSV:
- `called_date` - When you called
- `status` - Interested/Not interested/Callback/Closed
- `notes` - Call notes
- `next_action` - Follow-up needed

### 5.5: Regular Updates

Run the tool monthly to find NEW businesses:

```bash
# Force fresh data
python run_tool.py businesses.csv -o leads_january.csv --refresh
```

---

## Advanced Usage

### Option 1: Bypass Cache (Get Fresh Data)

```bash
python run_tool.py businesses.csv -o leads.csv --refresh
```

Use when:
- You want the latest data
- It's been more than 30 days
- Previous run had errors

### Option 2: Process Faster

```bash
python run_tool.py businesses.csv -o leads.csv --concurrency 10
```

Increases parallel requests from 5 to 10 (faster but more aggressive)

### Option 3: Custom Output Locations

```bash
python run_tool.py businesses.csv -o "C:\Sales\leads_jan_2025.csv" --report "C:\Sales\report_jan_2025.json"
```

### Option 4: Process Large Batches

For 1000+ businesses:

```bash
python run_tool.py large_list.csv -o leads.csv --concurrency 8
```

Expect ~3-4 hours for first run, then cached for future runs.

---

## Troubleshooting

### Problem: "Module not found" error

**Solution:**
```bash
pip install -r requirements.txt
```

### Problem: "File not found" error

**Solution:**
Check your file path:
```bash
# Windows - use quotes for paths with spaces
python run_tool.py "C:\My Documents\businesses.csv" -o leads.csv

# Or use full path
python run_tool.py "E:\Scraping tool\businesses.csv" -o leads.csv
```

### Problem: All businesses show score = -1

**Causes:**
1. Invalid Google Maps URLs
2. Fake/test data
3. Network issues

**Solution:**
- Check that `googleMapsUrl` column has real Google Maps links
- Try with `--refresh` flag
- Check internet connection

### Problem: Tool is very slow

**Normal behavior:**
- First run: 20-30 min for 100 businesses (checks all sources)
- Second run: < 1 minute (uses cache)

**Speed it up:**
```bash
python run_tool.py businesses.csv -o leads.csv --concurrency 10
```

### Problem: Many "403 Forbidden" or "404 Not Found" errors

**This is NORMAL!**
- Yelp, Facebook block automated requests
- Not all businesses have accounts on all platforms
- Tool continues with other sources

**No action needed** - the tool handles this gracefully.

### Problem: "python-whois library not installed"

**Solution:**
```bash
pip install python-whois
```

### Problem: CSV has wrong encoding (weird characters)

**Solution:**
When saving CSV, use UTF-8 encoding:
- Excel: Save As → CSV UTF-8
- Google Sheets: Download → CSV

### Problem: Want to clear cache

**Solution:**
```bash
# Delete cache folder
rmdir /s .cache

# Or use --refresh flag
python run_tool.py businesses.csv -o leads.csv --refresh
```

---

## Tips for Best Results

### 1. Include Website URLs
Businesses with websites get better scores because:
- WHOIS has high confidence weight (0.8)
- Wayback Machine provides additional signal
- More data sources = higher confidence

### 2. Use Real Google Maps URLs
The tool extracts data from Google Maps pages:
- Reviews
- Photos
- Business information

Fake URLs = no data

### 3. Start Small
Test with 10-20 businesses first:
```bash
# Create test file with first 20 rows
python run_tool.py test_20.csv -o test_output.csv
```

### 4. Run Monthly
New businesses register every day:
- Export fresh Google Maps data monthly
- Run tool with `--refresh` flag
- Compare with previous month

### 5. Focus on High Confidence
Prioritize businesses with:
- HIGH or MEDIUM confidence
- Score > 80
- PRIORITY_HIGH flag

### 6. Verify Low Confidence Leads
For LOW confidence or conflicting data:
- Check business website manually
- Look up in government databases
- Call to verify

---

## Complete Example Workflow

### Day 1: Data Collection

1. **Morning: Scrape Google Maps**
   ```
   - Open Google Maps
   - Search "software companies San Francisco"
   - Use extension to scrape 100 businesses
   - Export to businesses_sf.csv
   ```

2. **Afternoon: Run Age Detection**
   ```bash
   python run_tool.py businesses_sf.csv -o leads_sf.csv
   ```
   
   Wait 20-30 minutes for processing.

3. **Evening: Review Results**
   ```
   - Open leads_sf.csv in Excel
   - Filter for PRIORITY_HIGH
   - Sort by newnessScore (highest first)
   - Found 15 businesses < 6 months old!
   ```

### Day 2: Sales Calls

1. **Morning: Call Top 5 Leads**
   ```
   - Score 95+ businesses
   - HIGH confidence
   - Started in last 2 months
   ```

2. **Afternoon: Call Next 10 Leads**
   ```
   - Score 80-94 businesses
   - MEDIUM/HIGH confidence
   - Started in last 6 months
   ```

3. **Evening: Update Tracking**
   ```
   - Mark called businesses
   - Schedule follow-ups
   - Track interested leads
   ```

### Week 2: Follow-ups

1. **Re-run for New Businesses**
   ```bash
   # Get fresh data
   python run_tool.py businesses_sf.csv -o leads_sf_week2.csv --refresh
   ```

2. **Compare Results**
   ```
   - Check for newly registered businesses
   - Follow up with interested leads from Week 1
   ```

### Month 2: Expand

1. **New Geographic Area**
   ```
   - Scrape "software companies Austin"
   - Run age detection
   - Repeat process
   ```

2. **Track Success Rate**
   ```
   - How many calls converted?
   - Which score ranges work best?
   - Adjust targeting strategy
   ```

---

## Quick Reference Commands

```bash
# Basic usage
python run_tool.py input.csv -o output.csv

# Fresh data (bypass cache)
python run_tool.py input.csv -o output.csv --refresh

# Faster processing
python run_tool.py input.csv -o output.csv --concurrency 10

# Custom locations
python run_tool.py input.csv -o "C:\Sales\leads.csv" --report "C:\Sales\report.json"

# Help
python run_tool.py --help
```

---

## Support Files

- **START_HERE.md** - Quick start guide
- **USAGE_GUIDE.md** - Detailed usage instructions
- **QUICKSTART.md** - Quick reference
- **README.md** - Technical overview
- **.kiro/specs/business-age-detection/** - Full specification

---

## Summary Checklist

- [ ] Google Maps scraper installed and working
- [ ] Scraped business data to CSV
- [ ] CSV has required columns (name, address, googleMapsUrl)
- [ ] Python 3.9+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Ran tool successfully
- [ ] Reviewed output CSV
- [ ] Filtered for PRIORITY_HIGH businesses
- [ ] Created call list
- [ ] Started making sales calls!

---

**You're all set! Start finding your newest leads today!** 🚀

Questions? Check the other documentation files or the spec in `.kiro/specs/business-age-detection/`
