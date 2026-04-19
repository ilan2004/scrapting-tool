# Automated Google Maps Scraper - Setup Guide

## ✅ This is What You Need!

Automated scraping that works like the Chrome extension but more reliable.

---

## 🚀 Quick Setup (5 Minutes)

### Step 1: Install Required Packages

```bash
pip install selenium webdriver-manager
```

This installs:
- `selenium` - Browser automation
- `webdriver-manager` - Automatic Chrome driver management

### Step 2: Verify Chrome is Installed

The scraper uses Chrome browser. Make sure you have Chrome installed:
- Windows: Check if Chrome is in your programs
- If not: Download from https://www.google.com/chrome/

### Step 3: Test the Scraper

```bash
python automated_google_maps_scraper.py "restaurants in kerala" -n 10 -o test.csv
```

You should see:
- Chrome browser opens automatically
- Navigates to Google Maps
- Scrolls through results
- Extracts business data
- Saves to CSV

---

## 📖 Usage

### Basic Command

```bash
python automated_google_maps_scraper.py "YOUR SEARCH QUERY" -n NUMBER -o OUTPUT.csv
```

### Examples

```bash
# Scrape 20 restaurants in Kerala
python automated_google_maps_scraper.py "restaurants in kerala" -n 20 -o restaurants.csv

# Scrape 50 software companies in Bangalore
python automated_google_maps_scraper.py "software companies in bangalore" -n 50 -o software_companies.csv

# Scrape 100 hotels in Mumbai
python automated_google_maps_scraper.py "hotels in mumbai" -n 100 -o hotels.csv

# Scrape consulting firms in Delhi
python automated_google_maps_scraper.py "consulting firms in delhi" -n 30 -o consulting.csv
```

### Command Options

| Option | Description | Example |
|--------|-------------|---------|
| `query` | Search query (required) | `"restaurants in kerala"` |
| `-n` or `--max-results` | Number of results | `-n 50` |
| `-o` or `--output` | Output filename | `-o businesses.csv` |
| `--headless` | Run without showing browser | `--headless` |

---

## ⚡ Complete Workflow

### Step 1: Scrape Google Maps (5-10 minutes)

```bash
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv
```

**What happens:**
- Browser opens automatically
- Goes to Google Maps
- Searches for your query
- Scrolls through results
- Extracts: name, address, URL, website, phone, category
- Saves to CSV
- Closes browser

**Time:** ~5-10 minutes for 50 businesses

### Step 2: Run Age Detection (5-7 minutes)

```bash
python run_tool.py businesses.csv -o leads.csv
```

**What happens:**
- Checks 6 data sources for each business
- Calculates newness scores
- Assigns priority flags
- Saves prioritized lead list

**Time:** ~5-7 minutes for 50 businesses

### Step 3: Review Results (2 minutes)

```bash
# Open leads.csv in Excel
# Filter for PRIORITY_HIGH
# Sort by newnessScore (highest first)
# Start calling!
```

**Total Time: ~15 minutes for 50 prioritized leads!**

---

## 🎯 What You Get

### Input (Your Search):
```
"restaurants in kerala"
```

### Scraped Data (businesses.csv):
```csv
name,address,googleMapsUrl,website,phone,category
"Spice Garden Restaurant","MG Road, Kochi, Kerala 682016","https://www.google.com/maps/place/...","https://spicegarden.com","0484-1234567","Restaurant"
"Kerala Kitchen","Beach Road, Trivandrum, Kerala 695001","https://www.google.com/maps/place/...","https://keralakitchen.com","0471-7654321","Restaurant"
```

### Age Detection Output (leads.csv):
```csv
name,newnessScore,priorityFlag,confidenceLevel,estimatedRegistrationDate
"Spice Garden Restaurant",92,PRIORITY_HIGH,HIGH,2024-11-20
"Kerala Kitchen",78,PRIORITY_HIGH,MEDIUM,2024-08-15
```

---

## 💡 Pro Tips

### 1. Start with Small Numbers
```bash
# Test with 10 first
python automated_google_maps_scraper.py "restaurants in kerala" -n 10 -o test.csv

# Then scale up
python automated_google_maps_scraper.py "restaurants in kerala" -n 100 -o restaurants.csv
```

### 2. Use Specific Queries
```bash
# ✅ Good - Specific
"veg restaurants in kochi kerala"
"software companies in infopark kochi"
"hotels near cochin airport"

# ❌ Too broad
"restaurants"
"companies"
```

### 3. Run in Batches
```bash
# Batch 1: Kochi
python automated_google_maps_scraper.py "restaurants in kochi" -n 50 -o kochi.csv

# Batch 2: Trivandrum
python automated_google_maps_scraper.py "restaurants in trivandrum" -n 50 -o trivandrum.csv

# Combine later or process separately
```

### 4. Use Headless Mode for Speed
```bash
# Runs faster without showing browser
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv --headless
```

### 5. Interrupt and Resume
```bash
# If you need to stop: Press Ctrl+C
# The scraper will save what it collected so far
# Then run again to get more
```

---

## 🔧 Troubleshooting

### Problem: "selenium not found"

**Solution:**
```bash
pip install selenium webdriver-manager
```

### Problem: "Chrome driver not found"

**Solution:**
The scraper downloads it automatically. If it fails:
```bash
# Make sure Chrome browser is installed
# Update pip:
python -m pip install --upgrade pip

# Reinstall:
pip install --upgrade selenium webdriver-manager
```

### Problem: Browser opens but nothing happens

**Solution:**
1. Check your internet connection
2. Try a different search query
3. Run without `--headless` to see what's happening
4. Wait longer - Google Maps can be slow

### Problem: "No results found"

**Solution:**
1. Try a more specific query
2. Check the query works on Google Maps manually
3. Increase wait time (edit the script if needed)
4. Try without `--headless`

### Problem: Scraper is slow

**Solution:**
1. This is normal - Google Maps loads dynamically
2. Expect ~5-10 minutes for 50 businesses
3. Use `--headless` for slightly faster performance
4. Run overnight for large batches (500+)

### Problem: Some businesses missing data

**Solution:**
This is normal! Not all businesses have:
- Websites
- Phone numbers
- Complete addresses

The age detection tool works fine with partial data.

---

## ⏱️ Time Estimates

| Businesses | Scraping Time | Age Detection | Total |
|------------|---------------|---------------|-------|
| 10 | 2-3 min | 2 min | ~5 min |
| 20 | 3-5 min | 3-5 min | ~8 min |
| 50 | 5-10 min | 5-7 min | ~15 min |
| 100 | 10-20 min | 10-15 min | ~30 min |
| 500 | 50-100 min | 50-60 min | ~2 hours |

**Much faster than manual collection!**

---

## 🎓 Advanced Usage

### Scrape Multiple Locations

```bash
# Create a batch script
python automated_google_maps_scraper.py "restaurants in kochi" -n 50 -o kochi.csv
python automated_google_maps_scraper.py "restaurants in trivandrum" -n 50 -o trivandrum.csv
python automated_google_maps_scraper.py "restaurants in kozhikode" -n 50 -o kozhikode.csv

# Then combine or process separately
```

### Scrape Different Categories

```bash
python automated_google_maps_scraper.py "restaurants in kerala" -n 100 -o restaurants.csv
python automated_google_maps_scraper.py "hotels in kerala" -n 100 -o hotels.csv
python automated_google_maps_scraper.py "software companies in kerala" -n 100 -o software.csv
```

### Large Scale Scraping

```bash
# For 500+ businesses, run overnight
python automated_google_maps_scraper.py "restaurants in kerala" -n 500 -o large_batch.csv --headless

# Then process in the morning
python run_tool.py large_batch.csv -o leads.csv
```

---

## 📊 Output Format

The scraper creates a CSV with these columns:

```csv
name,address,googleMapsUrl,website,phone,email,category
```

**Directly compatible with the Age Detection tool!**

Just run:
```bash
python run_tool.py scraped_data.csv -o leads.csv
```

---

## ✅ Complete Example

### Scenario: Find new restaurants in Kerala

```bash
# Step 1: Scrape (5-10 min)
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o kerala_restaurants.csv

# Output:
# ✅ Saved 50 businesses to: kerala_restaurants.csv

# Step 2: Age Detection (5-7 min)
python run_tool.py kerala_restaurants.csv -o kerala_leads.csv

# Output:
# ✅ Processing Complete!
# Total businesses: 50
# Successful: 47
# PRIORITY_HIGH: 12 businesses

# Step 3: Review (2 min)
# Open kerala_leads.csv
# Filter for PRIORITY_HIGH
# Sort by newnessScore

# Step 4: Call! (Start making money!)
# Call the 12 PRIORITY_HIGH restaurants
# These are less than 6 months old
# Perfect for ERP sales!
```

**Total time: ~15 minutes from search to hot leads!**

---

## 🚀 Quick Start Commands

```bash
# 1. Install (one-time)
pip install selenium webdriver-manager

# 2. Test with 10 results
python automated_google_maps_scraper.py "restaurants in kerala" -n 10 -o test.csv

# 3. If it works, scale up
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv

# 4. Run age detection
python run_tool.py businesses.csv -o leads.csv

# 5. Open leads.csv and start calling!
```

---

## 🎯 Why This is Better Than the Extension

| Feature | Chrome Extension | Automated Scraper |
|---------|------------------|-------------------|
| **Works?** | ❌ Broken | ✅ Yes |
| **Reliable?** | ❌ No | ✅ Yes |
| **Speed** | ⚠️ Unknown | ✅ 5-10 min for 50 |
| **Customizable** | ❌ No | ✅ Yes |
| **Batch Processing** | ⚠️ Limited | ✅ Unlimited |
| **Error Handling** | ❌ Poor | ✅ Good |
| **Resumable** | ❌ No | ✅ Yes (Ctrl+C) |

---

## 📞 Support

### If scraper doesn't work:

1. Check Chrome is installed
2. Run: `pip install selenium webdriver-manager`
3. Try without `--headless` flag
4. Check internet connection
5. Try a different search query

### If age detection doesn't work:

See: `COMPLETE_WORKFLOW.md` → Troubleshooting

---

## 🎉 You're Ready!

```bash
# Install
pip install selenium webdriver-manager

# Scrape
python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv

# Detect Age
python run_tool.py businesses.csv -o leads.csv

# Call Leads!
# Open leads.csv and start making sales!
```

**Get your first automated leads in 15 minutes!** 🚀
