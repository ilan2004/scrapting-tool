# PDF Report Generator Guide

## 🎯 Overview

The PDF Report Generator creates professional, well-designed PDF reports from your leads CSV files. Perfect for sharing with teams, printing for sales calls, or presenting to management.

---

## 🚀 Quick Start

```bash
python generate_pdf_report.py leads.csv -o leads_report.pdf
```

That's it! Your professional PDF report is ready in seconds.

---

## 📋 What's Included in the PDF

### 1. Executive Summary
- Total leads count
- Average newness score
- HIGH priority leads count
- HIGH confidence leads count

### 2. Priority Distribution Table
- 🔥 HIGH priority: Count and percentage
- ✅ MEDIUM priority: Count and percentage
- ⚠️ LOW priority: Count and percentage

### 3. Top Priority Leads Section
- Shows leads with score > 80
- Highlighted in yellow for visibility
- Includes: Name, Score, Priority, Confidence, Phone
- Limited to top 10 for focus

### 4. Complete Lead List
- All leads sorted by newness score
- Color-coded rows (alternating for readability)
- HIGH priority rows highlighted in yellow
- Paginated (10 leads per page)
- Professional table styling

---

## 💻 Usage Examples

### Basic Usage
```bash
python generate_pdf_report.py leads.csv -o report.pdf
```

### Custom Output Name
```bash
python generate_pdf_report.py leads.csv -o january_2026_leads.pdf
```

### Different Input Files
```bash
# Restaurants
python generate_pdf_report.py restaurant_leads.csv -o restaurant_report.pdf

# Software companies
python generate_pdf_report.py software_leads.csv -o software_report.pdf

# Hotels
python generate_pdf_report.py hotel_leads.csv -o hotel_report.pdf
```

### Monthly Reports
```bash
# January
python generate_pdf_report.py leads_jan.csv -o report_january_2026.pdf

# February
python generate_pdf_report.py leads_feb.csv -o report_february_2026.pdf
```

---

## 📊 Sample Output

```
============================================================
PDF REPORT GENERATOR
============================================================

Input: leads.csv
Output: leads_report.pdf
Loading data from leads.csv...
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

---

## 🎨 PDF Features

### Professional Design
- Clean, modern layout
- Color-coded priorities
- Easy-to-read tables
- Professional fonts (Helvetica)
- Proper spacing and margins

### Color Scheme
- **Headers**: Dark blue (#34495e)
- **Summary table**: Blue (#3498db)
- **Priority table**: Green (#2ecc71)
- **HIGH priority rows**: Yellow highlight (#fff3cd)
- **Alternating rows**: Light gray (#f8f9fa)

### Priority Indicators
- 🔥 HIGH - Red fire emoji
- ✅ MEDIUM - Green checkmark
- ⚠️ LOW - Yellow warning

### Page Layout
- Letter size (8.5" x 11")
- 0.5" side margins
- 0.75" top/bottom margins
- Automatic pagination
- Page breaks between sections

---

## 📱 Use Cases

### 1. Team Meetings
```bash
# Generate report
python generate_pdf_report.py leads.csv -o team_meeting.pdf

# Print copies for team
# Distribute at meeting
# Discuss top priorities
```

### 2. Email Reports
```bash
# Generate report
python generate_pdf_report.py leads.csv -o weekly_report.pdf

# Email to stakeholders
# Professional presentation
# No Excel required
```

### 3. Sales Calls
```bash
# Generate report
python generate_pdf_report.py leads.csv -o sales_leads.pdf

# Print top priority section
# Take to field calls
# Easy reference
```

### 4. Management Presentations
```bash
# Generate report
python generate_pdf_report.py leads.csv -o management_report.pdf

# Present metrics
# Show priority distribution
# Demonstrate ROI
```

### 5. Monthly Tracking
```bash
# January
python generate_pdf_report.py jan_leads.csv -o jan_report.pdf

# February
python generate_pdf_report.py feb_leads.csv -o feb_report.pdf

# Compare month-over-month
# Track progress
# Identify trends
```

---

## 🔧 Requirements

### Installation
```bash
pip install reportlab
```

**Already installed?** Check with:
```bash
pip show reportlab
```

### Input CSV Format

Your CSV must include these columns:
- `name` - Business name
- `newnessScore` - Score (0-100 or -1)
- `priorityFlag` - PRIORITY_HIGH, PRIORITY_MEDIUM, or PRIORITY_LOW
- `confidenceLevel` - HIGH, MEDIUM, LOW, or NONE
- `phone` - Phone number (optional)

**Example:**
```csv
name,newnessScore,priorityFlag,confidenceLevel,phone
"Tech Startup Inc",95,PRIORITY_HIGH,HIGH,415-555-0100
"New Restaurant",82,PRIORITY_HIGH,MEDIUM,512-555-0200
"Consulting Firm",65,PRIORITY_MEDIUM,LOW,617-555-0300
```

---

## ⏱️ Performance

- **Processing time**: < 5 seconds for 100 leads
- **File size**: ~3-5 KB per page
- **Typical report**: 3-10 pages depending on lead count

---

## 🎯 Benefits

### vs CSV Files
✅ **Professional appearance** - Better than raw CSV
✅ **No Excel needed** - Anyone can view
✅ **Easy to print** - Ready for meetings
✅ **Visual overview** - See metrics at a glance
✅ **Highlighted priorities** - Top leads stand out

### vs Manual Reports
✅ **Instant generation** - Seconds, not hours
✅ **Consistent formatting** - Always professional
✅ **Automatic calculations** - No manual math
✅ **Error-free** - No copy-paste mistakes
✅ **Repeatable** - Same quality every time

---

## 💡 Pro Tips

### 1. Descriptive Filenames
```bash
# Good
python generate_pdf_report.py leads.csv -o restaurants_kerala_jan2026.pdf

# Better
python generate_pdf_report.py leads.csv -o high_priority_restaurants_kerala_jan2026.pdf
```

### 2. Filter Before Generating
```bash
# Filter CSV to HIGH priority only
# Then generate PDF for focused report
python generate_pdf_report.py high_priority_only.csv -o top_leads.pdf
```

### 3. Monthly Archives
```bash
# Create monthly folder
mkdir reports_2026

# Generate with date
python generate_pdf_report.py leads.csv -o reports_2026/jan_2026.pdf
```

### 4. Multiple Versions
```bash
# Full report
python generate_pdf_report.py all_leads.csv -o full_report.pdf

# High priority only
python generate_pdf_report.py high_priority.csv -o priority_report.pdf

# By region
python generate_pdf_report.py kerala_leads.csv -o kerala_report.pdf
```

### 5. Combine with Workflow
```bash
# Complete workflow
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv
python run_tool.py businesses.csv -o leads.csv
python generate_pdf_report.py leads.csv -o leads_report.pdf

# Now you have both CSV and PDF!
```

---

## 🔍 Troubleshooting

### Error: Module not found
```bash
# Install reportlab
pip install reportlab
```

### Error: File not found
```bash
# Check file exists
dir leads.csv

# Use full path
python generate_pdf_report.py "C:\path\to\leads.csv" -o report.pdf
```

### Error: Permission denied
```bash
# Close PDF if open
# Try different filename
python generate_pdf_report.py leads.csv -o leads_report_v2.pdf
```

### PDF looks wrong
- Make sure CSV has required columns
- Check for special characters in data
- Verify CSV is properly formatted

---

## 📚 Integration with Main Workflow

### Complete 3-Step Process

```bash
# Step 1: Scrape Google Maps
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv

# Step 2: Run Age Detection
python run_tool.py businesses.csv -o leads.csv

# Step 3: Generate PDF Report
python generate_pdf_report.py leads.csv -o leads_report.pdf
```

**Total time**: ~15 minutes for 50 prioritized leads + professional PDF report!

---

## 🎓 Advanced Usage

### Command Line Help
```bash
python generate_pdf_report.py --help
```

### Custom Output Location
```bash
# Save to specific folder
python generate_pdf_report.py leads.csv -o reports/january/leads.pdf
```

### Batch Processing
```bash
# Generate multiple reports
python generate_pdf_report.py restaurants.csv -o restaurant_report.pdf
python generate_pdf_report.py hotels.csv -o hotel_report.pdf
python generate_pdf_report.py software.csv -o software_report.pdf
```

---

## 📈 What You Get

### Before (CSV only)
- Raw data in spreadsheet
- Requires Excel to view
- Hard to share
- Not presentation-ready
- Manual formatting needed

### After (CSV + PDF)
- Professional PDF report
- Anyone can view
- Easy to share/print
- Presentation-ready
- Automatic formatting

---

## 🆘 Need Help?

1. Check this guide
2. Review `COMPLETE_WORKFLOW.md` for full workflow
3. Check `SUCCESS_SUMMARY.md` for examples
4. Review `generate_pdf_report.py` source code

---

## 📝 Summary

The PDF Report Generator transforms your leads CSV into a professional, shareable report in seconds. Perfect for:

- 📊 Team meetings and presentations
- 📧 Email reports to stakeholders
- 🖨️ Printed materials for sales calls
- 📱 Mobile-friendly viewing
- 📈 Monthly progress tracking

**One command. Professional results. Every time.** 🎯

---

**Ready to create your first PDF report?**

```bash
python generate_pdf_report.py leads.csv -o leads_report.pdf
```

**Done!** 🎉
