"""
Pain Point Scraper - Google Maps Negative Review Extractor

Visits each business's Google Maps page, sorts reviews by lowest rating,
and extracts 1-3 star reviews for pain point analysis.

Requirements:
    pip install selenium webdriver-manager

Usage:
    python pain_point_scraper.py kannur_event_planners.csv -o kannur_reviews.csv
    python pain_point_scraper.py kannur_event_planners.csv -o kannur_reviews.csv -n 10 --headless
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
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException,
    ElementClickInterceptedException, StaleElementReferenceException
)

try:
    from webdriver_manager.chrome import ChromeDriverManager
    HAS_WDM = True
except ImportError:
    HAS_WDM = False


class ReviewScraper:
    """Scrapes negative reviews from Google Maps business pages."""

    def __init__(self, headless=False):
        print("Initializing Review Scraper...")

        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        try:
            if HAS_WDM:
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            else:
                self.driver = webdriver.Chrome(options=chrome_options)
            if not headless:
                self.driver.maximize_window()
            print("[OK] Browser initialized")
        except Exception as e:
            print(f"[ERROR] Browser init failed: {e}")
            raise

        self.wait = WebDriverWait(self.driver, 10)

    def close(self):
        try:
            self.driver.quit()
        except Exception:
            pass

    def scrape_business_reviews(self, url, max_reviews=50):
        """
        Navigate to a Google Maps business URL, sort by lowest rating,
        and extract ALL negative reviews (1-3 stars).

        Scrolls until no new reviews load to capture every negative review.
        Returns list of review dicts.
        """
        reviews = []

        try:
            # 1. Open the business page
            self.driver.get(url)
            time.sleep(4)

            # 2. Open the reviews tab
            if not self._open_reviews_tab():
                return reviews

            time.sleep(2)

            # 3. Sort by lowest rating
            self._sort_by_lowest()
            time.sleep(3)

            # 4. Scroll until no new reviews load
            self._scroll_until_done(max_reviews)

            # 5. Expand truncated review text
            self._expand_all_reviews()
            time.sleep(1)

            # 6. Extract all visible reviews
            reviews = self._extract_reviews(max_reviews)

        except Exception as e:
            print(f"      [ERROR] Scraping failed: {e}")

        return reviews

    # ----------------------------------------------------------
    # STEP 2: Open Reviews Tab
    # ----------------------------------------------------------

    def _open_reviews_tab(self):
        """Click on the reviews tab/button."""
        try:
            # Strategy 1: Click the reviews tab button
            tab_selectors = [
                "button[aria-label*='Reviews']",
                "button[data-tab-index='1']",
                "button[aria-label*='review']",
            ]
            for sel in tab_selectors:
                try:
                    btn = self.driver.find_element(By.CSS_SELECTOR, sel)
                    btn.click()
                    time.sleep(1)
                    return True
                except (NoSuchElementException, ElementClickInterceptedException):
                    continue

            # Strategy 2: Click the rating summary
            try:
                rating_elem = self.driver.find_element(By.CSS_SELECTOR, "div.F7nice")
                rating_elem.click()
                time.sleep(1)
                return True
            except (NoSuchElementException, ElementClickInterceptedException):
                pass

            # Strategy 3: Click any element with review count text
            try:
                elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'review')]")
                for el in elements[:3]:
                    try:
                        el.click()
                        time.sleep(1)
                        return True
                    except Exception:
                        continue
            except Exception:
                pass

            print("      [WARN] Could not open reviews tab")
            return False

        except Exception as e:
            print(f"      [WARN] Reviews tab error: {e}")
            return False

    # ----------------------------------------------------------
    # STEP 3: Sort by Lowest Rating
    # ----------------------------------------------------------

    def _sort_by_lowest(self):
        """Click the sort dropdown and select 'Lowest rating'."""
        try:
            # Find and click the sort button
            sort_selectors = [
                "button[aria-label='Sort reviews']",
                "button[aria-label='Most relevant']",
                "button[data-value='Sort']",
                "button.g88MCb",
            ]

            sort_btn = None
            for sel in sort_selectors:
                try:
                    sort_btn = self.driver.find_element(By.CSS_SELECTOR, sel)
                    break
                except NoSuchElementException:
                    continue

            # Fallback: find button with "Sort" or "Most relevant" text
            if not sort_btn:
                try:
                    buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    for btn in buttons:
                        txt = btn.text.strip().lower()
                        if txt in ("sort", "most relevant", "newest", "highest rating", "lowest rating"):
                            sort_btn = btn
                            break
                except Exception:
                    pass

            if not sort_btn:
                print("      [WARN] Sort button not found")
                return

            sort_btn.click()
            time.sleep(2)

            # Now find and click "Lowest rating" in the dropdown menu
            menu_selectors = [
                # Direct menu item ID
                "//li[contains(@data-index, '')]",
                "//div[@role='menuitemradio']",
                "//li[@role='menuitemradio']",
            ]

            # Try to find "Lowest rating" text in any clickable menu item
            try:
                lowest_option = self.driver.find_element(
                    By.XPATH,
                    "//*[contains(text(), 'Lowest rating') or contains(text(), 'Lowest')]"
                )
                self.driver.execute_script("arguments[0].click();", lowest_option)
                print("      [OK] Sorted by lowest rating")
                return
            except NoSuchElementException:
                pass

            # Fallback: click the last menu item (usually Lowest rating)
            try:
                menu_items = self.driver.find_elements(
                    By.CSS_SELECTOR, "div[role='menuitemradio'], li[role='menuitemradio']"
                )
                if len(menu_items) >= 3:
                    # Lowest rating is typically the last option
                    self.driver.execute_script("arguments[0].click();", menu_items[-1])
                    print("      [OK] Sorted by lowest rating (fallback)")
                    return
            except Exception:
                pass

            print("      [WARN] Could not select 'Lowest rating'")

        except Exception as e:
            print(f"      [WARN] Sort failed: {e}")

    # ----------------------------------------------------------
    # STEP 4: Smart Scroll (loads ALL reviews)
    # ----------------------------------------------------------

    def _find_scrollable(self):
        """Find the scrollable reviews panel."""
        scrollable_selectors = [
            "div.m6QErb.DxyBCb.kA9KIf.dS8AEf",
            "div.m6QErb.DxyBCb",
            "div.m6QErb",
        ]
        for sel in scrollable_selectors:
            try:
                return self.driver.find_element(By.CSS_SELECTOR, sel)
            except NoSuchElementException:
                continue
        return None

    def _count_visible_reviews(self):
        """Count currently loaded review elements on page."""
        elems = self.driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
        if not elems:
            elems = self.driver.find_elements(By.CSS_SELECTOR, "div.jftiEf")
        return len(elems)

    def _scroll_until_done(self, max_reviews=50):
        """
        Keep scrolling until no new reviews appear.
        Stops if: no new reviews after 3 consecutive scrolls, or max reached.
        """
        scrollable = self._find_scrollable()
        if not scrollable:
            return

        prev_count = 0
        stale_scrolls = 0
        max_stale = 3  # stop after 3 scrolls with no new content

        for scroll_num in range(30):  # hard cap at 30 scrolls
            self.driver.execute_script(
                "arguments[0].scrollTop = arguments[0].scrollHeight", scrollable
            )
            time.sleep(1.5)

            current_count = self._count_visible_reviews()

            if current_count >= max_reviews:
                break

            if current_count == prev_count:
                stale_scrolls += 1
                if stale_scrolls >= max_stale:
                    break
            else:
                stale_scrolls = 0

            prev_count = current_count

    # ----------------------------------------------------------
    # STEP 5: Expand Truncated Reviews
    # ----------------------------------------------------------

    def _expand_all_reviews(self):
        """Click all 'More' buttons to expand truncated review text."""
        try:
            more_buttons = self.driver.find_elements(
                By.CSS_SELECTOR, "button.w8nwRe.kyuRq"
            )
            if not more_buttons:
                more_buttons = self.driver.find_elements(
                    By.XPATH, "//button[contains(text(), 'More')]"
                )

            for btn in more_buttons:
                try:
                    btn.click()
                    time.sleep(0.3)
                except Exception:
                    continue

        except Exception:
            pass

    # ----------------------------------------------------------
    # STEP 6: Extract Reviews
    # ----------------------------------------------------------

    def _extract_reviews(self, max_reviews=15):
        """Extract review data from all visible review elements."""
        reviews = []

        try:
            # Find all review containers
            review_elements = self.driver.find_elements(
                By.CSS_SELECTOR, "div[data-review-id]"
            )

            if not review_elements:
                # Fallback selector
                review_elements = self.driver.find_elements(
                    By.CSS_SELECTOR, "div.jftiEf"
                )

            for elem in review_elements:
                if len(reviews) >= max_reviews:
                    break

                try:
                    review = self._parse_single_review(elem)
                    if review and review['review_rating'] <= 3:
                        reviews.append(review)
                except (StaleElementReferenceException, Exception):
                    continue

        except Exception as e:
            print(f"      [WARN] Extract error: {e}")

        # Deduplicate reviews (same reviewer + same text)
        seen = set()
        unique_reviews = []
        for r in reviews:
            key = (r.get('reviewer_name', ''), r.get('review_text', '')[:80])
            if key not in seen:
                seen.add(key)
                unique_reviews.append(r)
        return unique_reviews

    def _parse_single_review(self, elem):
        """Parse a single review element into a dict."""
        review = {
            'review_rating': 0,
            'review_text': '',
            'reviewer_name': '',
            'review_date': '',
            'owner_reply': '',
        }

        # --- Rating ---
        try:
            # Google Maps uses aria-label like "5 stars" or "1 star" on the rating span
            star_elem = elem.find_element(By.CSS_SELECTOR, "span[role='img']")
            aria = star_elem.get_attribute("aria-label") or ""
            match = re.search(r'(\d)', aria)
            if match:
                review['review_rating'] = int(match.group(1))
        except NoSuchElementException:
            try:
                # Fallback: count filled star images
                stars = elem.find_elements(By.CSS_SELECTOR, "img.hCCjke[src*='star']")
                if stars:
                    review['review_rating'] = len(stars)
            except Exception:
                pass

        # Skip 4-5 star reviews early
        if review['review_rating'] > 3 or review['review_rating'] == 0:
            return None

        # --- Reviewer Name ---
        try:
            name_selectors = ["div.d4r55", "button.WEBjve div", "a.WEBjve"]
            for sel in name_selectors:
                try:
                    name_el = elem.find_element(By.CSS_SELECTOR, sel)
                    review['reviewer_name'] = name_el.text.strip()
                    if review['reviewer_name']:
                        break
                except NoSuchElementException:
                    continue
        except Exception:
            pass

        # --- Review Text ---
        try:
            text_selectors = ["span.wiI7pd", "div.MyEned span", "div.review-full-text"]
            for sel in text_selectors:
                try:
                    text_el = elem.find_element(By.CSS_SELECTOR, sel)
                    review['review_text'] = text_el.text.strip()
                    if review['review_text']:
                        break
                except NoSuchElementException:
                    continue
        except Exception:
            pass

        # --- Review Date ---
        try:
            date_selectors = ["span.rsqaWe", "span.dehysf"]
            for sel in date_selectors:
                try:
                    date_el = elem.find_element(By.CSS_SELECTOR, sel)
                    review['review_date'] = date_el.text.strip()
                    if review['review_date']:
                        break
                except NoSuchElementException:
                    continue
        except Exception:
            pass

        # --- Owner Reply ---
        try:
            reply_selectors = ["div.CDe7pd", "span.wiI7pd"]
            try:
                reply_container = elem.find_element(By.CSS_SELECTOR, "div.CDe7pd")
                review['owner_reply'] = reply_container.text.strip()
            except NoSuchElementException:
                pass
        except Exception:
            pass

        return review


# ==============================================================
# MAIN PIPELINE
# ==============================================================

def main():
    parser = argparse.ArgumentParser(
        description='Scrape negative Google Maps reviews for pain point analysis',
        epilog='Example: python pain_point_scraper.py kannur_event_planners.csv -o kannur -n 5'
    )
    parser.add_argument('input_csv', help='Business CSV with googleMapsUrl column')
    parser.add_argument('-o', '--output', default='output',
                        help='Output prefix (default: output). Creates {prefix}_reviews.csv, {prefix}_sales.csv, {prefix}_report.xlsx')
    parser.add_argument('-n', '--max-businesses', type=int, default=0,
                        help='Max businesses to process (0 = all)')
    parser.add_argument('--max-reviews', type=int, default=50,
                        help='Max negative reviews per business (default: 50 = all)')
    parser.add_argument('--headless', action='store_true', help='Run browser without GUI')
    parser.add_argument('--scrape-only', action='store_true',
                        help='Only scrape, skip analysis and Excel')

    args = parser.parse_args()

    reviews_csv = f"{args.output}_reviews.csv"

    # --- Load business CSV ---
    print("\n" + "=" * 60)
    print("PAIN POINT SCRAPER - Google Maps Negative Review Extractor")
    print("=" * 60)

    businesses = []
    with open(args.input_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get('name', '').strip()
            url = row.get('googleMapsUrl', '').strip()
            if name and url and 'google.com/maps/place/' in url:
                businesses.append(row)

    if not businesses:
        print("\n[ERROR] No businesses with valid Google Maps URLs found.")
        return 1

    if args.max_businesses > 0:
        businesses = businesses[:args.max_businesses]

    print(f"\n   Businesses to process: {len(businesses)}")
    print(f"   Max reviews/business:  {args.max_reviews}")
    print(f"   Output prefix:         {args.output}")
    print(f"   Headless mode:         {args.headless}")

    # --- Initialize scraper ---
    scraper = ReviewScraper(headless=args.headless)

    # --- Process each business ---
    all_reviews = []
    success_count = 0
    fail_count = 0

    print(f"\n{'=' * 60}")
    print("SCRAPING REVIEWS")
    print(f"{'=' * 60}\n")

    try:
        for i, biz in enumerate(businesses, 1):
            name = biz.get('name', 'Unknown')
            url = biz.get('googleMapsUrl', '')

            print(f"   [{i}/{len(businesses)}] {name}")

            try:
                reviews = scraper.scrape_business_reviews(url, args.max_reviews)

                if reviews:
                    for review in reviews:
                        review['business_name'] = name
                        review['google_maps_url'] = url
                    all_reviews.extend(reviews)
                    success_count += 1
                    print(f"      Found {len(reviews)} negative review(s)")
                else:
                    print(f"      No negative reviews found")
                    success_count += 1

            except Exception as e:
                print(f"      [ERROR] {e}")
                fail_count += 1

            # Small delay between businesses
            if i < len(businesses):
                time.sleep(2)

    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Saving collected reviews...")
    finally:
        scraper.close()

    # --- Write reviews CSV ---
    if all_reviews:
        fieldnames = [
            'business_name', 'google_maps_url',
            'review_rating', 'review_text', 'reviewer_name',
            'review_date', 'owner_reply'
        ]

        with open(reviews_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_reviews)

    # --- Scraping summary ---
    print(f"\n{'=' * 60}")
    print("SCRAPING COMPLETE")
    print(f"{'=' * 60}")
    print(f"\n   Businesses processed:  {success_count + fail_count}")
    print(f"   Successful:            {success_count}")
    print(f"   Failed:                {fail_count}")
    print(f"   Total reviews scraped: {len(all_reviews)}")
    print(f"   Reviews file:          {reviews_csv}")

    if not all_reviews:
        print(f"\n   No reviews were collected.")
        print(f"{'=' * 60}\n")
        return 0

    if args.scrape_only:
        print(f"{'=' * 60}\n")
        return 0

    # ==========================================================
    # AUTO-RUN: Analyze + Generate Excel
    # ==========================================================
    import subprocess
    import sys
    import os

    python = sys.executable
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # --- Step 2: Run pain_point_analyzer.py ---
    analyzer_script = os.path.join(script_dir, "pain_point_analyzer.py")
    if os.path.exists(analyzer_script):
        print(f"\n{'=' * 60}")
        print("STEP 2: ANALYZING PAIN POINTS")
        print(f"{'=' * 60}")

        result = subprocess.run(
            [python, analyzer_script, reviews_csv, args.input_csv, "-o", args.output],
            cwd=script_dir
        )

        if result.returncode != 0:
            print("[WARN] Analyzer had issues, continuing anyway...")
    else:
        print(f"\n[WARN] pain_point_analyzer.py not found, skipping analysis.")

    # --- Step 3: Generate Excel report ---
    excel_script = os.path.join(script_dir, "generate_sales_excel.py")
    sales_csv = f"{args.output}_sales.csv"
    excel_output = f"{args.output}_report.xlsx"

    if os.path.exists(excel_script) and os.path.exists(sales_csv):
        print(f"\n{'=' * 60}")
        print("STEP 3: GENERATING EXCEL REPORT")
        print(f"{'=' * 60}")

        result = subprocess.run(
            [python, excel_script, sales_csv, reviews_csv, "-o", excel_output],
            cwd=script_dir
        )

        if result.returncode == 0:
            print(f"\n{'=' * 60}")
            print("ALL DONE - YOUR FILES ARE READY")
            print(f"{'=' * 60}")
            print(f"\n   Reviews:      {reviews_csv}")
            print(f"   Sales sheet:  {sales_csv}")
            print(f"   Summary:      {args.output}_summary.csv")
            print(f"   Excel report: {excel_output}")
            print(f"\n   Open {excel_output} in Excel and start calling!")
            print(f"{'=' * 60}\n")
        else:
            print("[WARN] Excel generation had issues.")
    else:
        if not os.path.exists(excel_script):
            print(f"\n[WARN] generate_sales_excel.py not found, skipping Excel.")
        print(f"{'=' * 60}\n")

    return 0


if __name__ == '__main__':
    exit(main())
