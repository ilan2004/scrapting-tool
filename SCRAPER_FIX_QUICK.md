# Quick Fix: Google Maps Scraper Error

## Error: "TypeError: Failed to fetch"

---

## ⚡ Quick Fix (Try This First!)

### 1. Reload the Extension
```
1. Open: chrome://extensions/
2. Find: "Leads-Sniper Google Maps Scraper"
3. Click the reload icon 🔄
4. Try again
```

### 2. Restart Chrome
```
1. Close ALL Chrome windows
2. Reopen Chrome
3. Go to Google Maps
4. Search for businesses
5. Try extension again
```

### 3. Clear Cache
```
1. Press: Ctrl+Shift+Delete
2. Select: "All time"
3. Check: Cookies and Cached files
4. Click: "Clear data"
5. Restart Chrome
```

---

## 🔧 If Still Not Working

### Reinstall Extension

**Step 1: Remove**
```
chrome://extensions/ → Find extension → Remove
```

**Step 2: Reinstall**
```
1. chrome://extensions/
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select: "google maps scraper - 3.3.4\Installation file"
5. Click "Select Folder"
```

**Step 3: Grant Permissions**
```
Click "Details" → Enable all permissions
```

---

## ✅ Alternative: Manual Collection

If scraper keeps failing, collect data manually:

### Manual Method:
```
1. Search Google Maps: "restaurants in New York"
2. Click on each business
3. Copy to Excel:
   - Name
   - Address  
   - Google Maps URL (from browser)
   - Website
4. Save as CSV
5. Run: python run_tool.py your_data.csv -o leads.csv
```

**The Age Detection tool works with ANY CSV data!**

---

## 📋 Required CSV Format

```csv
name,address,googleMapsUrl,website
"Business Name","123 Main St, City, State","https://maps.google.com/?cid=123","https://website.com"
```

---

## 🎯 Remember

**The scraper is just for collecting initial data.**

**The Age Detection tool is the valuable part!**

It doesn't matter if you:
- Use the scraper
- Collect data manually
- Have existing business data

As long as you have a CSV with business info, the Age Detection tool will find the newest businesses!

---

## 📞 Quick Test

After fixing:
```
1. Go to: https://www.google.com/maps
2. Search: "software companies san francisco"
3. Wait for results
4. Click extension icon
5. Should work now!
```

---

## 🆘 Still Stuck?

See **GOOGLE_MAPS_SCRAPER_FIX.md** for detailed solutions.

Or just use manual collection - it works great!
