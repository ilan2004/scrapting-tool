# Automated Scraper - Quick Start

## ⚡ 3 Commands to Get Leads

### 1. Install (One-Time, 1 minute)

```bash
pip install selenium webdriver-manager
```

### 2. Scrape (5-10 minutes for 50 businesses)

```bash
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv
```

### 3. Get Prioritized Leads (5-7 minutes)

```bash
python run_tool.py businesses.csv -o leads.csv
```

**Done! Open `leads.csv` and call PRIORITY_HIGH businesses!**

---

## 📖 Examples

```bash
# Restaurants in Kerala (50 results)
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o restaurants.csv

# Software companies in Bangalore (100 results)
python automated_google_maps_scraper.py "software companies in bangalore" -n 100 -o software.csv

# Hotels in Mumbai (30 results)
python automated_google_maps_scraper.py "hotels in mumbai" -n 30 -o hotels.csv

# Run faster without showing browser
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv --headless
```

---

## ⏱️ Time Estimates

| Businesses | Scraping | Age Detection | Total |
|------------|----------|---------------|-------|
| 10 | 2-3 min | 2 min | ~5 min |
| 50 | 5-10 min | 5-7 min | ~15 min |
| 100 | 10-20 min | 10-15 min | ~30 min |

---

## 🔧 Troubleshooting

### Error: "selenium not found"
```bash
pip install selenium webdriver-manager
```

### Error: "Chrome not found"
- Install Chrome browser from https://www.google.com/chrome/

### Scraper opens browser but does nothing
- Check internet connection
- Try without `--headless` flag
- Wait longer (Google Maps can be slow)

---

## 📊 What You Get

### Scraped Data (businesses.csv):
```csv
name,address,googleMapsUrl,website,phone,category
"Restaurant Name","Full Address","https://maps.google.com/...","https://website.com","phone","category"
```

### Prioritized Leads (leads.csv):
```csv
name,newnessScore,priorityFlag,confidenceLevel,estimatedRegistrationDate
"Restaurant Name",95,PRIORITY_HIGH,HIGH,2024-12-15
```

**Focus on PRIORITY_HIGH businesses with scores > 80!**

---

## 🎯 Complete Workflow

```bash
# 1. Install packages (one-time)
pip install selenium webdriver-manager

# 2. Scrape Google Maps
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv

# 3. Run age detection
python run_tool.py businesses.csv -o leads.csv

# 4. Open leads.csv in Excel
# 5. Filter for PRIORITY_HIGH
# 6. Sort by newnessScore (highest first)
# 7. Start calling!
```

---

## 💡 Pro Tips

1. **Start small**: Test with `-n 10` first
2. **Use specific queries**: "veg restaurants in kochi" not just "restaurants"
3. **Run in batches**: 50 businesses at a time
4. **Use headless mode**: Add `--headless` for faster scraping
5. **Interrupt safely**: Press Ctrl+C to stop, it saves progress

---

## 📚 More Help

- **AUTOMATED_SCRAPER_SETUP.md** - Complete setup guide
- **COMPLETE_WORKFLOW.md** - Full workflow documentation
- **QUICK_REFERENCE.md** - Command reference

---

## 🚀 Get Started Now!

```bash
pip install selenium webdriver-manager
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv
python run_tool.py businesses.csv -o leads.csv
```

**Get automated leads in 15 minutes!** 🔥
