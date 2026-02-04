# Manual Google Maps Data Collection - Easy Template

Since the Chrome extension isn't working, here's the **fastest and most reliable** way to collect Google Maps data.

---

## 📋 Quick Collection Method (Recommended)

### Step 1: Create Excel Template

Open Excel or Google Sheets and create these columns:

```
name | address | googleMapsUrl | website | phone | email | category
```

### Step 2: Search Google Maps

1. Go to: https://www.google.com/maps
2. Search for your target (e.g., "software companies San Francisco")
3. You'll see a list of businesses on the left

### Step 3: Collect Data (Fast Method)

For each business in the list:

1. **Click on the business** (in the left panel)
2. **Copy the information:**
   - **Name**: Copy from the top
   - **Address**: Click "Copy address" or copy manually
   - **Google Maps URL**: Copy from browser address bar (important!)
   - **Website**: Click website link, copy URL
   - **Phone**: Copy if shown
   - **Category**: Copy business type

3. **Paste into Excel** (one row per business)

4. **Repeat** for 10-20 businesses (start small!)

### Step 4: Save as CSV

1. File → Save As
2. Choose "CSV (Comma delimited)"
3. Name it: `businesses.csv`
4. Save to your project folder

### Step 5: Run Age Detection Tool

```bash
python run_tool.py businesses.csv -o leads.csv
```

**Done!** You now have prioritized leads sorted by newness.

---

## ⚡ Speed Tips

### Keyboard Shortcuts:
- `Ctrl+C` - Copy
- `Ctrl+V` - Paste
- `Tab` - Move to next cell in Excel
- `Alt+Tab` - Switch between Chrome and Excel

### Workflow:
1. Click business in Google Maps
2. `Ctrl+C` name → `Alt+Tab` → `Ctrl+V` in Excel
3. `Tab` → Copy address → `Alt+Tab` → `Ctrl+V`
4. `Tab` → Copy URL from browser → `Alt+Tab` → `Ctrl+V`
5. `Tab` → Copy website → `Alt+Tab` → `Ctrl+V`
6. Press `Enter` → Next row
7. `Alt+Tab` back to Google Maps
8. Click next business

**You can collect 20 businesses in 10-15 minutes!**

---

## 📊 Example Data

Here's what your CSV should look like:

```csv
name,address,googleMapsUrl,website,phone,email,category
"Tech Startup Inc","123 Silicon Valley Blvd, San Jose, CA 95110","https://www.google.com/maps/place/Tech+Startup+Inc/@37.3382,-121.8863,17z","https://techstartup.com","408-555-0100","","Software Development"
"Green Cafe","456 Main St, Portland, OR 97201","https://www.google.com/maps/place/Green+Cafe/@45.5152,-122.6784,17z","https://greencafe.com","503-555-0200","","Restaurant"
"Fitness Studio","789 Wellness Ave, Austin, TX 78701","https://www.google.com/maps/place/Fitness+Studio/@30.2672,-97.7431,17z","https://fitnessstudio.com","512-555-0300","","Gym"
```

---

## 🎯 What to Collect (Priority Order)

### Required (Must Have):
1. ✅ **name** - Business name
2. ✅ **address** - Full address
3. ✅ **googleMapsUrl** - URL from browser address bar

### Highly Recommended:
4. ✅ **website** - Business website (helps get better age data!)

### Optional (Nice to Have):
5. ⭐ **phone** - Phone number
6. ⭐ **email** - Email address
7. ⭐ **category** - Business type

**Minimum needed**: name, address, googleMapsUrl
**Best results**: Include website too!

---

## 🚀 Fast Collection Template

Copy this into Excel/Google Sheets:

### Template with Sample Data:

| name | address | googleMapsUrl | website | phone | email | category |
|------|---------|---------------|---------|-------|-------|----------|
| Example Corp | 123 Main St, City, ST 12345 | https://www.google.com/maps/place/... | https://example.com | 555-0100 | | Software |
| | | | | | | |
| | | | | | | |

**Instructions:**
1. Copy the header row
2. Delete the example row
3. Start filling in real business data
4. Save as CSV when done

---

## 📱 Mobile Collection (Alternative)

You can also collect on your phone:

1. Open Google Maps app
2. Search for businesses
3. For each business:
   - Tap to open
   - Tap "Share" → Copy link (this is the googleMapsUrl)
   - Copy name, address, website
   - Paste into Google Sheets on phone
4. Export to CSV from Google Sheets
5. Transfer to computer
6. Run age detection tool

---

## 🎓 Pro Tips

### 1. Start Small
- Collect 10-20 businesses first
- Test with age detection tool
- Then collect more

### 2. Focus on Quality
- **Always include website URLs** - they give better age data
- Double-check Google Maps URLs are correct
- Ensure addresses are complete

### 3. Batch Collection
- Collect 20 businesses
- Run age detection
- Review results
- Collect 20 more
- Repeat

### 4. Use Google Sheets
- Easier to share/collaborate
- Auto-saves
- Can export to CSV easily
- Access from anywhere

### 5. Create Templates
- Save your Excel template
- Reuse for different searches
- Faster setup each time

---

## ⏱️ Time Estimates

| Businesses | Collection Time | Age Detection | Total |
|------------|----------------|---------------|-------|
| 10 | 5-7 minutes | 2-3 minutes | ~10 min |
| 20 | 10-15 minutes | 5-7 minutes | ~20 min |
| 50 | 25-35 minutes | 12-15 minutes | ~45 min |
| 100 | 50-70 minutes | 25-30 minutes | ~90 min |

**First time is slower, but you'll get faster with practice!**

---

## ✅ Quality Checklist

Before saving your CSV, check:

- [ ] All businesses have a name
- [ ] All businesses have an address
- [ ] All businesses have a Google Maps URL
- [ ] Website URLs are included (when available)
- [ ] No empty rows in the middle
- [ ] File saved as CSV format
- [ ] File is in your project folder

---

## 🔧 Common Issues

### Issue: Excel adds extra quotes
**Solution**: Use Google Sheets instead, or save as "CSV UTF-8"

### Issue: Special characters look weird
**Solution**: Save as "CSV UTF-8" encoding

### Issue: Google Maps URL is too long
**Solution**: That's fine! Copy the whole URL from the address bar

### Issue: Business doesn't have a website
**Solution**: Leave website column empty, tool will still work

### Issue: Can't find email address
**Solution**: Leave email empty, it's optional

---

## 📊 After Collection

Once you have your CSV:

```bash
# Run age detection
python run_tool.py businesses.csv -o leads.csv

# Open results
# leads.csv will be sorted by newness (newest first)

# Filter in Excel:
# - priorityFlag = "PRIORITY_HIGH"
# - newnessScore >= 80
# - confidenceLevel = "HIGH" or "MEDIUM"

# Start calling the top businesses!
```

---

## 🎯 Why Manual Collection is Better

### Advantages:
✅ **More reliable** - No extension errors
✅ **Better data quality** - You verify each entry
✅ **No blocking** - Google doesn't block manual browsing
✅ **Flexible** - Collect exactly what you need
✅ **Learning** - You see the businesses as you collect

### Disadvantages:
⚠️ Takes more time (but not much!)
⚠️ Manual work (but only 10-15 min for 20 businesses)

**The age detection tool is where the real value is!**
Manual collection is just the first step.

---

## 📋 Quick Reference

### Minimum CSV Format:
```csv
name,address,googleMapsUrl,website
"Business Name","Full Address","https://www.google.com/maps/place/...","https://website.com"
```

### Collection Workflow:
```
1. Search Google Maps
2. Click business
3. Copy: name, address, URL, website
4. Paste into Excel
5. Repeat for 10-20 businesses
6. Save as CSV
7. Run: python run_tool.py businesses.csv -o leads.csv
8. Open leads.csv
9. Call PRIORITY_HIGH businesses!
```

---

## 🆘 Need Help?

See these guides:
- **COMPLETE_WORKFLOW.md** → Step 1: Getting Google Maps Data
- **QUICK_REFERENCE.md** → CSV Format Requirements
- **START_HERE.md** → Complete beginner guide

---

## 🎉 You're Ready!

Manual collection is:
- ✅ Fast (10-15 min for 20 businesses)
- ✅ Reliable (no extension errors)
- ✅ High quality (you verify data)
- ✅ Works every time

**Start collecting now and get your first leads in 20 minutes!** 🚀

---

## 📝 Blank Template

Copy this into Excel to get started:

```
name,address,googleMapsUrl,website,phone,email,category
```

Then start filling in businesses from Google Maps!
