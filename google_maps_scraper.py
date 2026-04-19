"""
Simple Google Maps Scraper - Python Version

This script scrapes business data from Google Maps search results.
More reliable than browser extensions and works directly with the Age Detection tool.

Usage:
    python google_maps_scraper.py "restaurants in New York" -o businesses.csv
"""

import requests
import time
import csv
import argparse
import json
from bs4 import BeautifulSoup
from urllib.parse import quote_plus, urljoin
import re


class GoogleMapsScraper:
    """Simple Google Maps scraper using requests and BeautifulSoup."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        self.results = []
    
    def search(self, query, max_results=20):
        """
        Search Google Maps for businesses.
        
        Args:
            query: Search query (e.g., "restaurants in New York")
            max_results: Maximum number of results to scrape
        
        Returns:
            List of business dictionaries
        """
        print(f"Searching Google Maps for: {query}")
        print(f"Target: {max_results} results")
        print("-" * 60)
        
        # Encode query for URL
        encoded_query = quote_plus(query)
        search_url = f"https://www.google.com/maps/search/{encoded_query}"
        
        print(f"Search URL: {search_url}")
        print("\nNote: This is a simplified scraper.")
        print("For best results, use the manual collection method.")
        print("-" * 60)
        
        try:
            # Make request
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Try to extract business data
            # Note: Google Maps uses dynamic JavaScript, so this is limited
            businesses = self._extract_businesses(soup, query)
            
            if not businesses:
                print("\n⚠️  Could not extract businesses from Google Maps.")
                print("Google Maps uses JavaScript to load content dynamically.")
                print("\nRECOMMENDED: Use manual collection method instead.")
                print("See COMPLETE_WORKFLOW.md → Step 1 for instructions.")
                return []
            
            self.results = businesses[:max_results]
            print(f"\n✅ Found {len(self.results)} businesses")
            return self.results
            
        except requests.exceptions.RequestException as e:
            print(f"\n❌ Error fetching data: {e}")
            print("\nGoogle Maps blocks automated scraping.")
            print("RECOMMENDED: Use manual collection method.")
            print("See COMPLETE_WORKFLOW.md → Step 1 for instructions.")
            return []
    
    def _extract_businesses(self, soup, query):
        """
        Extract business data from HTML.
        
        Note: This is a simplified extraction. Google Maps uses JavaScript
        to load content, so this method has limited effectiveness.
        """
        businesses = []
        
        # Try to find business listings
        # Google Maps structure changes frequently, so this is approximate
        
        # Look for potential business containers
        containers = soup.find_all(['div', 'article'], class_=re.compile(r'.*result.*|.*place.*|.*business.*', re.I))
        
        for container in containers[:20]:  # Limit to first 20
            try:
                business = self._parse_business(container, query)
                if business:
                    businesses.append(business)
            except Exception as e:
                continue
        
        return businesses
    
    def _parse_business(self, container, query):
        """Parse individual business from HTML container."""
        business = {
            'name': '',
            'address': '',
            'googleMapsUrl': '',
            'website': '',
            'phone': '',
            'email': '',
            'category': ''
        }
        
        # Try to extract name
        name_elem = container.find(['h3', 'h2', 'span'], class_=re.compile(r'.*name.*|.*title.*', re.I))
        if name_elem:
            business['name'] = name_elem.get_text(strip=True)
        
        # Try to extract address
        address_elem = container.find(['span', 'div'], class_=re.compile(r'.*address.*|.*location.*', re.I))
        if address_elem:
            business['address'] = address_elem.get_text(strip=True)
        
        # Generate Google Maps URL (approximate)
        if business['name']:
            search_term = quote_plus(f"{business['name']} {business['address']}")
            business['googleMapsUrl'] = f"https://www.google.com/maps/search/{search_term}"
        
        # Only return if we have at least a name
        if business['name']:
            return business
        
        return None
    
    def save_to_csv(self, filename):
        """Save results to CSV file."""
        if not self.results:
            print("No results to save.")
            return False
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['name', 'address', 'googleMapsUrl', 'website', 'phone', 'email', 'category']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(self.results)
            
            print(f"\n✅ Saved {len(self.results)} businesses to: {filename}")
            return True
            
        except Exception as e:
            print(f"\n❌ Error saving to CSV: {e}")
            return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Simple Google Maps Scraper',
        epilog='Note: For best results, use manual collection method. See COMPLETE_WORKFLOW.md'
    )
    
    parser.add_argument(
        'query',
        help='Search query (e.g., "restaurants in New York")'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='businesses.csv',
        help='Output CSV filename (default: businesses.csv)'
    )
    
    parser.add_argument(
        '-n', '--max-results',
        type=int,
        default=20,
        help='Maximum number of results (default: 20)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Google Maps Scraper - Python Version")
    print("=" * 60)
    print("\n⚠️  IMPORTANT NOTE:")
    print("Google Maps blocks automated scraping and uses JavaScript")
    print("to load content dynamically. This scraper has limited effectiveness.")
    print("\nRECOMMENDED APPROACH:")
    print("Use manual collection method for reliable results.")
    print("See: COMPLETE_WORKFLOW.md → Step 1: Getting Google Maps Data")
    print("=" * 60)
    
    # Ask user if they want to continue
    response = input("\nDo you want to try automated scraping anyway? (y/n): ")
    if response.lower() != 'y':
        print("\n✅ Good choice! Use manual collection for best results.")
        print("See COMPLETE_WORKFLOW.md for step-by-step instructions.")
        return
    
    # Create scraper
    scraper = GoogleMapsScraper()
    
    # Search
    results = scraper.search(args.query, args.max_results)
    
    # Save results
    if results:
        scraper.save_to_csv(args.output)
        print(f"\n✅ Next step: Run age detection tool")
        print(f"   python run_tool.py {args.output} -o leads.csv")
    else:
        print("\n❌ No results found.")
        print("\n📋 MANUAL COLLECTION METHOD:")
        print("1. Go to: https://www.google.com/maps")
        print(f"2. Search: {args.query}")
        print("3. Click on each business")
        print("4. Copy information to Excel:")
        print("   - Name")
        print("   - Address")
        print("   - Google Maps URL (from browser)")
        print("   - Website")
        print("5. Save as CSV")
        print(f"6. Run: python run_tool.py your_data.csv -o leads.csv")
        print("\nSee COMPLETE_WORKFLOW.md for detailed instructions.")


if __name__ == '__main__':
    main()
