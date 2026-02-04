# Fixing "TypeError: Failed to fetch" in Google Maps Scraper

## Problem
The Leads-Sniper Google Maps Scraper extension shows: **"TypeError: Failed to fetch"**

This error typically occurs due to:
1. Network/CORS issues
2. Extension permissions not granted
3. Google Maps blocking the extension
4. Extension needs to be reloaded
5. Chrome security settings

---

## Solution 1: Reload the Extension (Try This First!)

### Step 1: Open Chrome Extensions
```
1. Open Chrome
2. Type in address bar: chrome://extensions/
3. Press Enter
```

### Step 2: Enable Developer Mode
```
1. Look for "Developer mode" toggle (top right)
2. Turn it ON
```

### Step 3: Reload the Extension
```
1. Find "Leads-Sniper Google Maps Scraper" in the list
2. Click the circular reload icon 🔄
3. Or click "Remove" and reinstall:
   - Click "Load unpacked"
   - Select folder: "google maps scraper - 3.3.4/Installation file/"
```

### Step 4: Test Again
```
1. Go to Google Maps
2. Search for businesses
3. Click the extension icon
4. Try scraping again
```

---

## Solution 2: Check Extension Permissions

### Step 1: Verify Permissions
```
1. Go to chrome://extensions/
2. Find "Leads-Sniper Google Maps Scraper"
3. Click "Details"
4. Scroll to "Permissions"
```

### Step 2: Ensure These Permissions Are Granted
- ✅ Read and change all your data on all websites
- ✅ Manage your tabs and browsing activity
- ✅ Store unlimited amount of client-side data

### Step 3: Grant Missing Permissions
```
1. If any permission is missing, click "Details"
2. Enable all permissions
3. Reload the extension
```

---

## Solution 3: Clear Chrome Cache and Cookies

### Step 1: Clear Browser Data
```
1. Press Ctrl+Shift+Delete (Windows) or Cmd+Shift+Delete (Mac)
2. Select "All time"
3. Check:
   - Cookies and other site data
   - Cached images and files
4. Click "Clear data"
```

### Step 2: Restart Chrome
```
1. Close all Chrome windows
2. Reopen Chrome
3. Go to Google Maps
4. Try the extension again
```

---

## Solution 4: Check Google Maps URL

The extension only works on specific Google Maps URLs.

### Correct URLs:
✅ `https://www.google.com/maps/search/restaurants+in+new+york`
✅ `https://www.google.com/maps/search/software+companies+san+francisco`
✅ Any URL with `/maps/search/` or `/maps/place/`

### Incorrect URLs:
❌ `https://www.google.com/maps` (homepage without search)
❌ `https://maps.google.com` (old domain)

### Fix:
```
1. Go to Google Maps
2. Search for something (e.g., "restaurants in New York")
3. Wait for results to load
4. THEN click the extension icon
```

---

## Solution 5: Disable Other Extensions

Other extensions might conflict with the scraper.

### Step 1: Disable Other Extensions
```
1. Go to chrome://extensions/
2. Disable all other extensions temporarily
3. Keep only "Leads-Sniper Google Maps Scraper" enabled
```

### Step 2: Test
```
1. Go to Google Maps
2. Search for businesses
3. Try scraping
```

### Step 3: Re-enable Extensions One by One
```
If it works, re-enable other extensions one at a time
to find which one causes the conflict
```

---

## Solution 6: Update Chrome

### Check Chrome Version
```
1. Click three dots (⋮) in top right
2. Help → About Google Chrome
3. Chrome will auto-update if needed
4. Restart Chrome
```

### Required Version
- Chrome 88 or higher (for Manifest V3 support)

---

## Solution 7: Check Internet Connection

### Test Connection
```
1. Open a new tab
2. Try loading: https://www.google.com
3. If it doesn't load, check your internet
```

### Firewall/Antivirus
```
1. Check if firewall is blocking Chrome
2. Temporarily disable antivirus
3. Try the extension again
```

---

## Solution 8: Reinstall the Extension Completely

### Step 1: Remove Extension
```
1. Go to chrome://extensions/
2. Find "Leads-Sniper Google Maps Scraper"
3. Click "Remove"
4. Confirm removal
```

### Step 2: Restart Chrome
```
1. Close all Chrome windows
2. Reopen Chrome
```

### Step 3: Reinstall Extension
```
1. Go to chrome://extensions/
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Navigate to: "E:\Scraping tool\google maps scraper - 3.3.4\Installation file"
5. Click "Select Folder"
```

### Step 4: Grant Permissions
```
1. Click "Details" on the extension
2. Grant all permissions
3. Reload the extension
```

---

## Solution 9: Check for Google Maps Changes

Google frequently updates Maps, which can break scrapers.

### Workaround:
If the extension is broken due to Google Maps updates, you have two options:

### Option A: Manual Export (Temporary Solution)
```
1. Search Google Maps manually
2. Copy business information to a spreadsheet:
   - Name
   - Address
   - Google Maps URL (from address bar)
   - Website
   - Phone
3. Save as CSV
4. Use with the Age Detection tool
```

### Option B: Use Alternative Scraper
```
Look for updated Google Maps scrapers:
1. Check Chrome Web Store for alternatives
2. Or use web-based scraping services
3. Export to CSV format
```

---

## Solution 10: Check Extension Console for Errors

### Step 1: Open Extension Console
```
1. Go to chrome://extensions/
2. Enable "Developer mode"
3. Find "Leads-Sniper Google Maps Scraper"
4. Click "Inspect views: service worker" or "background page"
```

### Step 2: Check Console Tab
```
1. Look for error messages in red
2. Common errors:
   - CORS errors → Network issue
   - 403 Forbidden → Google blocking
   - Network error → Internet issue
```

### Step 3: Take Screenshot
```
If you see errors, take a screenshot
This helps identify the specific issue
```

---

## Alternative: Use the Age Detection Tool Without Scraper

If the scraper continues to fail, you can still use the Age Detection tool:

### Method 1: Manual Data Collection
```
1. Search Google Maps manually
2. Click on each business
3. Copy information to Excel:
   - name
   - address
   - googleMapsUrl (copy from browser address bar)
   - website
4. Save as CSV
5. Run: python run_tool.py your_manual_data.csv -o leads.csv
```

### Method 2: Use Existing Data
```
If you have any existing business data:
1. Format it as CSV with required columns
2. Add Google Maps URLs manually
3. Run the Age Detection tool
```

---

## Quick Troubleshooting Checklist

Try these in order:

- [ ] 1. Reload the extension (chrome://extensions/ → 🔄)
- [ ] 2. Restart Chrome completely
- [ ] 3. Clear cache and cookies
- [ ] 4. Check you're on a Google Maps search results page
- [ ] 5. Disable other extensions
- [ ] 6. Check internet connection
- [ ] 7. Update Chrome to latest version
- [ ] 8. Reinstall the extension completely
- [ ] 9. Check extension console for specific errors
- [ ] 10. Try manual data collection as backup

---

## Common Error Messages and Fixes

### "TypeError: Failed to fetch"
→ **Solution**: Reload extension, clear cache, check internet

### "Extension context invalidated"
→ **Solution**: Reload the extension

### "Cannot access Google Maps"
→ **Solution**: Check you're on a search results page, not homepage

### "Permission denied"
→ **Solution**: Grant all permissions in extension details

### "Network error"
→ **Solution**: Check internet connection, disable VPN

---

## Still Not Working?

### Option 1: Use Manual Collection
Follow the manual data collection method above.

### Option 2: Alternative Tools
Consider these alternatives:
- Outscraper (web-based)
- PhantomBuster (automation tool)
- Apify (scraping platform)

All can export to CSV format compatible with the Age Detection tool.

### Option 3: Contact Extension Support
If you purchased the extension:
1. Contact the vendor support
2. Report the "TypeError: Failed to fetch" error
3. Ask for updated version

---

## Testing the Fix

After trying any solution:

### Test Steps:
```
1. Open Chrome
2. Go to: https://www.google.com/maps
3. Search: "restaurants in New York"
4. Wait for results to load (see list on left)
5. Click extension icon
6. Click "Start Scraping" or similar button
7. Watch for progress
```

### Success Indicators:
✅ Extension popup opens without errors
✅ Scraping progress bar appears
✅ Business count increases
✅ Export button becomes available

### If Still Failing:
→ Use manual data collection method
→ The Age Detection tool works with ANY CSV data

---

## Important Notes

1. **Google Maps Scraping Limitations**
   - Google actively blocks automated scraping
   - Extensions may break when Google updates Maps
   - Rate limiting may occur with heavy usage

2. **Legal Considerations**
   - Check Google Maps Terms of Service
   - Ensure compliance with data protection laws
   - Use scraped data responsibly

3. **Alternative Approach**
   - Manual collection is slower but more reliable
   - The Age Detection tool is the valuable part
   - Data source (manual vs automated) doesn't matter

---

## Summary

The "TypeError: Failed to fetch" error is usually fixed by:
1. **Reloading the extension** (most common fix)
2. **Clearing cache and restarting Chrome**
3. **Reinstalling the extension**

If none of these work, **manual data collection** is a reliable alternative that works perfectly with the Age Detection tool.

**The Age Detection tool is the real value** - it doesn't matter how you get the initial business data!

---

## Next Steps

1. Try Solution 1 (Reload Extension)
2. If that doesn't work, try Solution 8 (Reinstall)
3. If still failing, use manual collection
4. Run Age Detection tool on your data
5. Get your prioritized leads!

**The Age Detection tool will work regardless of how you collect the initial data!** 🚀
