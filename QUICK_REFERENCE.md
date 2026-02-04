# Quick Reference Card

## 🚀 Basic Commands

```bash
# Step 1: Run age detection
python run_tool.py businesses.csv -o leads.csv

# Step 2: Generate PDF report
python generate_pdf_report.py leads.csv -o leads_report.pdf
```

## 📊 Score Meanings

| Score | Age | Action |
|-------|-----|--------|
| 90-100 | < 1 month | 🔥 CALL TODAY |
| 80-89 | 1-3 months | 🔥 Call this week |
| 70-79 | 3-6 months | ✅ Call soon |
| 50-69 | 6-12 months | ✅ Good lead |
| 0-49 | 12+ months | ⚠️ Lower priority |
| -1 | Unknown | ❌ Skip |

## 🎯 Priority Flags

- **PRIORITY_HIGH** 🔥 → Call first (< 6 months old)
- **PRIORITY_MEDIUM** ✅ → Call second (6-12 months)
- **PRIORITY_LOW** ⚠️ → Call last (12+ months)

## 🎓 Confidence Levels

- **HIGH** ✅ → Very reliable (3+ sources agree)
- **MEDIUM** ✅ → Reliable (2 sources agree)
- **LOW** ⚠️ → Less reliable (1 source or conflicts)
- **NONE** ❌ → No data found

## 📝 Required CSV Columns

```csv
name,address,googleMapsUrl,website
```

- ✅ `name` - Required
- ✅ `address` - Required
- ✅ `googleMapsUrl` - Required
- ✅ `website` - Optional but recommended

## ⚙️ Common Commands

```bash
# Basic usage
python run_tool.py input.csv -o output.csv

# Fresh data (bypass cache)
python run_tool.py input.csv -o output.csv --refresh

# Faster processing
python run_tool.py input.csv -o output.csv --concurrency 10

# Help
python run_tool.py --help
```

## 📂 Output Files

- **leads.csv** - Prioritized lead list (sorted by newness)
- **leads_report.pdf** - Professional PDF report with charts and tables
- **summary_report.json** - Statistics and metrics
- **.cache/** - Cached data (30-day freshness)

## ⏱️ Processing Time

- **First run**: 20-30 min for 100 businesses
- **Cached run**: < 1 minute

## 🔍 Data Sources Checked

1. Google Reviews (weight: 0.6)
2. Google Photos (weight: 0.4)
3. WHOIS (weight: 0.8)
4. Yelp/Facebook/LinkedIn (weight: 0.6)
5. Wayback Machine (weight: 0.4)
6. Government DBs (weight: 1.0)

## 📞 Sales Call Priority

1. **Score 90+** + HIGH confidence → Call TODAY
2. **Score 80-89** + MEDIUM/HIGH confidence → Call this week
3. **Score 70-79** + HIGH confidence → Call next week

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| Module not found | `pip install -r requirements.txt` |
| File not found | Use full path in quotes |
| All scores = -1 | Check Google Maps URLs are valid |
| Tool is slow | Normal for first run, use cache |
| 403/404 errors | Normal! Tool handles gracefully |

## 📈 Excel Filtering

1. Open `leads.csv`
2. Data → Filter
3. Filter `priorityFlag` = "PRIORITY_HIGH"
4. Filter `confidenceLevel` = "HIGH" or "MEDIUM"
5. Filter `newnessScore` >= 80
6. Sort by `newnessScore` (highest first)

## 💡 Tips

- ✅ Include website URLs for better results
- ✅ Start with 10-20 businesses to test
- ✅ Run monthly to find new businesses
- ✅ Focus on HIGH/MEDIUM confidence
- ✅ Use `--refresh` for fresh data

## 📚 Documentation

- **COMPLETE_WORKFLOW.md** - Full step-by-step guide
- **USAGE_GUIDE.md** - Detailed instructions
- **START_HERE.md** - Quick start
- **WORKFLOW_DIAGRAM.txt** - Visual workflow

## 🆘 Need Help?

1. Check **COMPLETE_WORKFLOW.md** for detailed steps
2. Check **Troubleshooting** section above
3. Review `.kiro/specs/business-age-detection/` for specs

---

**Print this page for quick reference!** 📄
