"""
Automated Google Maps Scraper using Selenium

This script automatically scrapes business data from Google Maps search results.
Works like a browser extension but more reliable.

Requirements:
    pip install selenium webdriver-manager

Usage:
    python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv
"""

import time
import csv
import argparse
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager


class GoogleMapsScraper:
    """Automated Google Maps scraper using Selenium."""
    
    def __init__(self, headless=False):
        """
        Initialize the scraper.
        
        Args:
            headless: Run browser in headless mode (no GUI)
        """
        print("Initializing Google Maps Scraper...")
        
        # Setup Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Add user agent
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Initialize driver
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.maximize_window()
            print("✅ Browser initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing browser: {e}")
            print("\nTrying alternative method...")
            self.driver = webdriver.Chrome(options=chrome_options)
        
        self.wait = WebDriverWait(self.driver, 10)
        self.results = []
    
    def search(self, query, max_results=20):
        """
        Search Google Maps and scrape business data.
        
        Args:
            query: Search query (e.g., "restaurants in kerala")
            max_results: Maximum number of results to scrape
        
        Returns:
            List of business dictionaries
        """
        print(f"\n{'='*60}")
        print(f"Searching: {query}")
        print(f"Target: {max_results} results")
        print(f"{'='*60}\n")
        
        try:
            # Navigate to Google Maps
            search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
            print(f"Opening: {search_url}")
            self.driver.get(search_url)
            
            # Wait for results to load
            print("Waiting for results to load...")
            time.sleep(5)
            
            # Find the scrollable results panel
            try:
                results_panel = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='feed']"))
                )
                print("✅ Results panel found")
            except TimeoutException:
                print("❌ Could not find results panel")
                print("Trying alternative selectors...")
                results_panel = self.driver.find_element(By.CSS_SELECTOR, "div.m6QErb")
            
            # Scroll and collect results
            print(f"\nStarting to scrape businesses...")
            print(f"{'='*60}")
            
            scraped_count = 0
            last_height = 0
            scroll_attempts = 0
            max_scroll_attempts = 50
            
            while scraped_count < max_results and scroll_attempts < max_scroll_attempts:
                # Process new businesses
                num_elements = len(self.driver.find_elements(By.CSS_SELECTOR, "div.Nv2PK"))
                for i in range(scraped_count, num_elements):
                    if scraped_count >= max_results:
                        break
                    
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, "div.Nv2PK")
                        if i >= len(elements): continue
                        element = elements[i]
                        
                        business = self._extract_business_data(element, scraped_count + 1)
                        if business:
                            # Add a placeholder for oldest review if extraction failed or was skipped
                            if 'oldest_review_date' not in business:
                                business['oldest_review_date'] = ""
                            
                            if business not in self.results:
                                self.results.append(business)
                                scraped_count += 1
                                print(f"✅ [{scraped_count}/{max_results}] {business['name']} (Est: {business.get('oldest_review_date', 'Unknown')})")
                    except Exception as e:
                        print(f"⚠️  Error extracting business: {e}")
                        continue
                
                # Scroll down to load more results
                try:
                    results_panel = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='feed']")))
                except:
                    results_panel = self.driver.find_element(By.CSS_SELECTOR, "div.m6QErb")

                self.driver.execute_script(
                    "arguments[0].scrollTop = arguments[0].scrollHeight",
                    results_panel
                )
                time.sleep(2)
                
                # Check if we've reached the end
                new_height = self.driver.execute_script(
                    "return arguments[0].scrollHeight",
                    results_panel
                )
                
                if new_height == last_height:
                    scroll_attempts += 1
                    if scroll_attempts >= 3:
                        print("\n⚠️  Reached end of results or no more results available")
                        break
                else:
                    scroll_attempts = 0
                
                last_height = new_height
            
            print(f"\n{'='*60}")
            print(f"✅ Scraping complete! Found {len(self.results)} businesses")
            print(f"{'='*60}\n")
            
            return self.results
            
        except Exception as e:
            print(f"\n❌ Error during scraping: {e}")
            print(f"Scraped {len(self.results)} businesses before error")
            return self.results
    
    def _extract_phone(self):
        """Extract phone number using multiple strategies."""
        # Strategy 1: Data item ID (Current)
        try:
            phone_elem = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='phone']")
            phone = phone_elem.get_attribute('aria-label')
            if phone:
                return phone.replace('Phone: ', '').replace('Call phone number ', '').strip()
        except:
            pass
            
        # Strategy 2: Aria label search (Backup)
        try:
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                label = btn.get_attribute('aria-label') or ""
                if label.startswith("Phone:") or label.startswith("Call:"):
                    return label.replace('Phone: ', '').replace('Call: ', '').strip()
        except:
            pass

        # Strategy 3: Partial Text Search in specific containers
        try:
            # Look for any element containing typical phone patterns
            # This is a bit risky but good fallback
            main_content = self.driver.find_element(By.CSS_SELECTOR, "div[role='main']")
            content_text = main_content.text
            # Look for lines starting with +91 or typical patterns
            # regex for basic Indian/US phone formats
            matches = re.findall(r'(?:\+91[\-\s]?)?[0-9]{10}', content_text)
            if matches:
                return matches[0]
        except:
            pass
            
        return ""

    def _extract_address(self):
        """Extract address using multiple strategies."""
        # Strategy 1: Specific button (Current)
        try:
            address_elem = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id='address']")
            address = address_elem.get_attribute('aria-label')
            if address:
                return address.replace('Address: ', '').strip()
        except:
            pass
            
        # Strategy 2: Class selector (Alternative)
        try:
            address_elem = self.driver.find_element(By.CSS_SELECTOR, "div.rogA2c")
            address = address_elem.text.strip()
            if address:
                return address
        except:
            pass

        # Strategy 3: Aria label search
        try:
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                label = btn.get_attribute('aria-label') or ""
                if label.startswith("Address:"):
                    return label.replace('Address: ', '').strip()
        except:
            pass
            
        return "Address not found"

    def _extract_oldest_review_date(self):
        """Navigate to reviews and find the oldest review date."""
        try:
            # 1. Click on the reviews tab/button
            # Try different strategies for the reviews button
            try:
                # Strategy: Click the rating summary which usually expands reviews
                summary_rating = self.driver.find_element(By.CSS_SELECTOR, "div.F7nice")
                summary_rating.click()
            except:
                review_selectors = [
                     "button[aria-label^='Reviews for']",
                     "button[data-tab-index='1']",
                     "div.jANrlb",
                     "button.hh7fF"
                ]
                
                reviews_btn = None
                for selector in review_selectors:
                    try:
                        reviews_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if reviews_btn: 
                            reviews_btn.click()
                            break
                    except: continue
            
            time.sleep(2)

            # 2. Find the reviews scrollable container
            scrollable_div = None
            scroll_selectors = ["div.m6QErb.DByne", "div[role='main']", "div.review-dialog-list"]
            for sel in scroll_selectors:
                try:
                    scrollable_div = self.driver.find_element(By.CSS_SELECTOR, sel)
                    if scrollable_div: break
                except: continue

            if not scrollable_div:
                return "Scrollable reviews area not found"

            # 3. Scroll to the bottom (limited)
            # We don't want to scroll 1000 reviews. Let's limit to 3-5 scrolls.
            last_height = self.driver.execute_script("return arguments[0].scrollHeight", scrollable_div)
            for _ in range(3): # Limit to 3 scrolls for speed
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
                time.sleep(2)
                new_height = self.driver.execute_script("return arguments[0].scrollHeight", scrollable_div)
                if new_height == last_height:
                    break
                last_height = new_height

            # 4. Find the last review element and extract date
            # Instead of relying on fragile CSS class names, look for relative dates like "2 years ago"
            review_dates = self.driver.find_elements(By.XPATH, "//*[contains(text(), ' ago')]")

            
            if review_dates:
                # Filter out empty texts and take the last one
                valid_dates = [d.text.strip() for d in review_dates if d.text.strip()]
                if valid_dates:
                    return valid_dates[-1]
            
            return "No review dates found"
            
        except Exception as e:
            # print(f"Debug: Error in oldest review extraction: {e}")
            return "Error extracting"

    def _extract_business_data(self, element, index):
        """Extract data from a single business element."""
        business = {
            'name': '',
            'address': '',
            'googleMapsUrl': '',
            'website': '',
            'phone': '',
            'email': '',
            'category': '',
            'oldest_review_date': ''
        }
        
        try:
            # Click on the business to open details
            element.click()
            time.sleep(2)  # Give time for details to load
            
            # Extract name
            try:
                name_elem = self.driver.find_element(By.CSS_SELECTOR, "h1.DUwDvf")
                business['name'] = name_elem.text.strip()
            except:
                try:
                    name_elem = element.find_element(By.CSS_SELECTOR, "div.qBF1Pd")
                    business['name'] = name_elem.text.strip()
                except:
                    business['name'] = f"Business {index}"
            
            # Extract address
            business['address'] = self._extract_address()
            
            # Get Google Maps URL
            business['googleMapsUrl'] = self.driver.current_url
            
            # Extract website
            try:
                website_elem = self.driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']")
                business['website'] = website_elem.get_attribute('href')
            except:
                business['website'] = ""
            
            # Extract phone
            business['phone'] = self._extract_phone()
            
            # Extract category
            try:
                category_elem = self.driver.find_element(By.CSS_SELECTOR, "button.DkEaL")
                business['category'] = category_elem.text.strip()
            except:
                business['category'] = ""
            
            # Extract oldest review date
            business['oldest_review_date'] = self._extract_oldest_review_date()
            
            # Go back to results
            try:
                back_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Back']")
                back_btn.click()
                time.sleep(1.5)
            except:
                # some locales use different labels, try another selector if present
                try:
                    self.driver.find_element(By.CSS_SELECTOR, "button.hYB1gc").click()
                    time.sleep(1.5)
                except: pass
                
            return business
            
        except Exception as e:
            print(f"⚠️  Error extracting business details: {e}")
            return None
    
    def save_to_csv(self, filename):
        """Save results to CSV file."""
        if not self.results:
            print("❌ No results to save")
            return False
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['name', 'address', 'googleMapsUrl', 'website', 'phone', 'email', 'category', 'oldest_review_date']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(self.results)
            
            print(f"✅ Saved {len(self.results)} businesses to: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving to CSV: {e}")
            return False
    
    def close(self):
        """Close the browser."""
        try:
            self.driver.quit()
            print("\n✅ Browser closed")
        except:
            pass


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Automated Google Maps Scraper',
        epilog='Example: python automated_google_maps_scraper.py "restaurants in kerala" -n 50 -o businesses.csv'
    )
    
    parser.add_argument(
        'query',
        help='Search query (e.g., "restaurants in kerala")'
    )
    
    parser.add_argument(
        '-n', '--max-results',
        type=int,
        default=20,
        help='Maximum number of results to scrape (default: 20)'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='businesses.csv',
        help='Output CSV filename (default: businesses.csv)'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run browser in headless mode (no GUI)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("AUTOMATED GOOGLE MAPS SCRAPER")
    print("=" * 60)
    print(f"\nQuery: {args.query}")
    print(f"Max Results: {args.max_results}")
    print(f"Output: {args.output}")
    print(f"Headless: {args.headless}")
    
    scraper = None
    
    try:
        # Create scraper
        scraper = GoogleMapsScraper(headless=args.headless)
        
        # Search and scrape
        results = scraper.search(args.query, args.max_results)
        
        # Save results
        if results:
            scraper.save_to_csv(args.output)
            
            print(f"\n{'='*60}")
            print("NEXT STEPS:")
            print(f"{'='*60}")
            print(f"1. Review the scraped data: {args.output}")
            print(f"2. Run age detection:")
            print(f"   python run_tool.py {args.output} -o leads.csv")
            print(f"3. Open leads.csv and call PRIORITY_HIGH businesses!")
            print(f"{'='*60}\n")
        else:
            print("\n❌ No results found. Try:")
            print("1. Different search query")
            print("2. Check your internet connection")
            print("3. Run without --headless to see what's happening")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user")
        if scraper and scraper.results:
            print(f"Saving {len(scraper.results)} businesses collected so far...")
            scraper.save_to_csv(args.output)
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Chrome is installed")
        print("2. Run: pip install selenium webdriver-manager")
        print("3. Check your internet connection")
        print("4. Try running without --headless flag")
    
    finally:
        if scraper:
            scraper.close()


if __name__ == '__main__':
    main()
