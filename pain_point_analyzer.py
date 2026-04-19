"""
Pain Point Analyzer — Sales Intelligence Generator for Event Planners

Combines negative review data with business info to produce
a SALES-READY sheet with priority scores and pitch strategies.

Usage:
    python pain_point_analyzer.py reviews.csv businesses.csv -o output_prefix

Output:
    {output}_sales.csv    - per-business sales sheet (main output)
    {output}_summary.csv  - aggregate pain point summary
"""

import csv
import re
import argparse
from collections import defaultdict
from datetime import datetime


# ============================================================
# PAIN POINT CATEGORIES
# ============================================================

PAIN_CATEGORIES = {
    "communication": [
        "no response", "didn't reply", "no answer", "ignored",
        "not reachable", "didn't pick", "late reply",
        "not responding", "not properly responding", "no callback",
        "didn't respond", "unreachable", "didn't call",
        "no communication", "couldn't reach", "didn't inform",
    ],
    "execution": [
        "late", "delayed", "not on time", "missed",
        "didn't come", "forgot", "last minute",
        "disorganised", "disorganized", "unorganized",
        "not prepared", "no coordination", "lack of coordination",
        "haphazard", "hurriedly", "overlooked",
        "wrong", "mix up", "mixed up", "messed up",
        "didn't meet", "didn't match", "not as expected",
    ],
    "digital_presence": [
        "no website", "can't find online", "no portfolio",
        "no instagram", "no details", "no social media",
        "no online", "couldn't find", "no photos online",
    ],
    "delivery_quality": [
        "bad quality", "poor quality", "blurry",
        "not satisfied", "disappointing", "late delivery",
        "unsatisfied", "bad experience", "worst",
        "terrible", "shoddy", "pathetic", "horrible",
        "below expectation", "didn't meet expectation",
        "not good", "very bad", "poor", "substandard",
        "clueless", "didn't know",
    ],
    "pricing_trust": [
        "overpriced", "extra charge", "hidden charges",
        "not worth", "expensive", "not worthy",
        "scam", "cheat", "cheating", "fraud", "fruad",
        "demanding payment", "extra money",
        "overcharge", "overbill",
    ],
    "professionalism": [
        "rude", "unprofessional", "bad behaviour",
        "attitude", "arrogant", "lack of professionalism",
        "incompetence", "incompetent", "negligent",
        "no respect", "manners", "careless",
        "not professional", "zero attention",
    ],
}


# ============================================================
# PITCH TEMPLATES
# ============================================================

PITCH_TEMPLATES = {
    "communication": "We help you capture and respond to every inquiry instantly.",
    "execution": "We ensure vendors show up on time and events run without chaos.",
    "digital_presence": "We build a simple website so clients can find and trust you.",
    "delivery_quality": "We set up a system to track and deliver work on time.",
    "pricing_trust": "We make your pricing transparent so clients trust you from day one.",
    "professionalism": "We help you build a professional brand that clients love.",
}

SOLUTION_MAP = {
    "communication": "CRM / WhatsApp Auto-Reply",
    "execution": "Event Management Software",
    "digital_presence": "Website + Google Profile",
    "delivery_quality": "Project Tracking Tool",
    "pricing_trust": "Quotation & Invoice Software",
    "professionalism": "Brand & Training Package",
}


# ============================================================
# CORE FUNCTIONS
# ============================================================

def categorize_review(text):
    """
    Match review text against all pain point categories.
    Returns a set of matching category names.
    A single review can match multiple categories.
    """
    if not text:
        return set()

    text_lower = text.lower()
    matched = set()

    for category, keywords in PAIN_CATEGORIES.items():
        for keyword in keywords:
            if keyword in text_lower:
                matched.add(category)
                break  # one keyword match is enough per category

    return matched


def parse_review_age(date_text):
    """
    Parse relative date text like '2 years ago', '8 months ago', 'a month ago'
    into approximate number of months.
    Returns None if unparseable.
    """
    if not date_text or not isinstance(date_text, str):
        return None

    text = date_text.strip().lower()

    # Handle "a week ago", "a month ago", "a year ago"
    if text == "a week ago":
        return 0
    if text == "a month ago":
        return 1
    if text == "a year ago":
        return 12

    # Match patterns like "2 weeks ago", "8 months ago", "3 years ago"
    match = re.match(r'(\d+)\s+(week|month|year)s?\s+ago', text)
    if match:
        value = int(match.group(1))
        unit = match.group(2)
        if unit == "week":
            return max(0, value // 4)  # rough weeks-to-months
        elif unit == "month":
            return value
        elif unit == "year":
            return value * 12

    return None


def classify_business_age(oldest_review_date):
    """
    Classify business age based on oldest_review_date string.
    Returns: 'very_new', 'growing', 'established', or 'unknown'
    """
    months = parse_review_age(oldest_review_date)
    if months is None:
        return "unknown"
    if months < 6:
        return "very_new"
    elif months <= 24:
        return "growing"
    else:
        return "established"


def calculate_priority_score(age, issues, avg_rating, has_website):
    """
    Calculate priority score (0-100) for a business.

    +20 if very_new
    +15 if communication issues
    +15 if execution issues
    +10 if no website
    +10 if delivery_quality issues
    +10 if low rating (<4)
    +5 per additional category present
    """
    score = 0

    if age == "very_new":
        score += 20

    # Primary high-value issues
    primary_counted = set()

    if "communication" in issues:
        score += 15
        primary_counted.add("communication")

    if "execution" in issues:
        score += 15
        primary_counted.add("execution")

    if not has_website or "digital_presence" in issues:
        score += 10
        primary_counted.add("digital_presence")

    if "delivery_quality" in issues:
        score += 10
        primary_counted.add("delivery_quality")

    if avg_rating is not None and avg_rating < 4:
        score += 10

    # +5 for every additional category beyond the ones already counted above
    for issue in issues:
        if issue not in primary_counted:
            score += 5

    return min(score, 100)


def generate_pitch(issues):
    """
    Generate a combined pitch line and recommended solutions
    based on detected pain point categories.
    """
    if not issues:
        return ("General business improvement opportunity.",
                "Consultation Call")

    # Order issues by pitch priority
    priority_order = [
        "communication", "execution", "digital_presence",
        "delivery_quality", "pricing_trust", "professionalism"
    ]

    ordered_issues = [i for i in priority_order if i in issues]

    # Build pitch line — combine top 2 issues max for clarity
    pitch_parts = []
    for issue in ordered_issues[:2]:
        pitch_parts.append(PITCH_TEMPLATES[issue])
    pitch_line = " ".join(pitch_parts)

    # Build solution list
    solutions = []
    for issue in ordered_issues:
        solutions.append(SOLUTION_MAP[issue])
    recommended_solution = " + ".join(solutions)

    return pitch_line, recommended_solution


# ============================================================
# DATA LOADING
# ============================================================

def load_reviews(reviews_csv):
    """
    Load reviews CSV and group by business_name.
    Returns: dict of business_name -> list of review dicts
    """
    grouped = defaultdict(list)

    with open(reviews_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get('business_name', '').strip()
            if name:
                grouped[name].append(row)

    print(f"   Loaded reviews for {len(grouped)} businesses")
    return grouped


def load_businesses(businesses_csv):
    """
    Load original business CSV.
    Returns: dict of business_name -> business row dict
    """
    businesses = {}

    with open(businesses_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get('name', '').strip()
            if name:
                businesses[name] = row

    print(f"   Loaded {len(businesses)} businesses from source CSV")
    return businesses


def match_business(review_name, businesses_dict):
    """
    Find a matching business record.
    Tries exact match first, then normalized match.
    """
    # Exact match
    if review_name in businesses_dict:
        return businesses_dict[review_name]

    # Normalized match (lowercase, strip extra spaces)
    review_norm = re.sub(r'\s+', ' ', review_name.lower().strip())
    for biz_name, biz_data in businesses_dict.items():
        biz_norm = re.sub(r'\s+', ' ', biz_name.lower().strip())
        if review_norm == biz_norm:
            return biz_data

    return None


# ============================================================
# MAIN ANALYSIS
# ============================================================

def analyze(reviews_csv, businesses_csv, output_prefix):
    """
    Main analysis pipeline.

    1. Load reviews CSV -> group by business
    2. Load original business CSV
    3. Merge both datasets
    4. For each business: categorize -> score -> pitch
    5. Write sales sheet + summary
    """
    print("\n" + "=" * 60)
    print("PAIN POINT ANALYZER - Sales Intelligence Generator")
    print("=" * 60)

    # ---- Load data ----
    print("\n1. Loading data...")
    reviews_by_business = load_reviews(reviews_csv)
    businesses = load_businesses(businesses_csv)

    # ---- Analyze each business ----
    print("\n2. Analyzing businesses...")
    sales_rows = []
    category_totals = defaultdict(int)
    total_scored = 0
    total_priority_sum = 0

    # Process businesses that have reviews
    processed_names = set()

    for biz_name, reviews in reviews_by_business.items():
        biz_data = match_business(biz_name, businesses)

        # Get business info
        phone = ""
        website = ""
        oldest_review_date = ""

        if biz_data:
            phone = biz_data.get('phone', '').strip()
            website = biz_data.get('website', '').strip()
            oldest_review_date = biz_data.get('oldest_review_date', '').strip()

        has_website = bool(website) and website.lower() not in ('', 'nan', 'none')

        # Categorize all reviews and collect excerpts
        all_issues = set()
        ratings = []
        excerpts = []

        for review in reviews:
            text = review.get('review_text', '')
            matched = categorize_review(text)
            all_issues.update(matched)

            # Collect review excerpt (first 120 chars of non-empty reviews)
            if text.strip():
                excerpt = text.strip().replace('\n', ' ').replace('\r', ' ')
                if len(excerpt) > 120:
                    excerpt = excerpt[:117] + '...'
                excerpts.append(excerpt)

            # Parse rating
            try:
                rating = int(review.get('review_rating', 0))
                if 1 <= rating <= 5:
                    ratings.append(rating)
            except (ValueError, TypeError):
                pass

        # If no website, add digital_presence issue
        if not has_website:
            all_issues.add("digital_presence")

        # Average rating
        avg_rating = sum(ratings) / len(ratings) if ratings else None

        # Business age
        age = classify_business_age(oldest_review_date)

        # Priority score
        priority = calculate_priority_score(age, all_issues, avg_rating, has_website)

        # Pitch
        pitch_line, recommended_solution = generate_pitch(all_issues)

        # Track totals
        for issue in all_issues:
            category_totals[issue] += 1
        total_scored += 1
        total_priority_sum += priority

        # Build row
        sales_rows.append({
            'business_name': biz_name,
            'phone': phone,
            'website': website,
            'has_website': 'yes' if has_website else 'no',
            'business_age': age,
            'total_negative_reviews': len(reviews),
            'avg_rating': f"{avg_rating:.1f}" if avg_rating else '',
            'detected_issues': ', '.join(sorted(all_issues)) if all_issues else 'none',
            'priority_score': priority,
            'review_excerpts': ' | '.join(excerpts[:5]),
            'pitch_line': pitch_line,
            'recommended_solution': recommended_solution,
        })

        processed_names.add(biz_name)

    # Also add businesses that have NO reviews but are in the businesses CSV
    # (they still might have no website = a pitch opportunity)
    for biz_name, biz_data in businesses.items():
        if biz_name in processed_names:
            continue

        phone = biz_data.get('phone', '').strip()
        website = biz_data.get('website', '').strip()
        oldest_review_date = biz_data.get('oldest_review_date', '').strip()
        has_website = bool(website) and website.lower() not in ('', 'nan', 'none')

        issues = set()
        if not has_website:
            issues.add("digital_presence")

        age = classify_business_age(oldest_review_date)
        priority = calculate_priority_score(age, issues, None, has_website)

        if priority > 0:
            pitch_line, recommended_solution = generate_pitch(issues)

            for issue in issues:
                category_totals[issue] += 1
            total_scored += 1
            total_priority_sum += priority

            sales_rows.append({
                'business_name': biz_name,
                'phone': phone,
                'website': website,
                'has_website': 'yes' if has_website else 'no',
                'business_age': age,
                'total_negative_reviews': 0,
                'detected_issues': ', '.join(sorted(issues)) if issues else 'none',
                'priority_score': priority,
                'pitch_line': pitch_line,
                'recommended_solution': recommended_solution,
            })

    # Sort by priority score (highest first)
    sales_rows.sort(key=lambda r: r['priority_score'], reverse=True)

    print(f"   Analyzed {len(sales_rows)} businesses")

    # ---- Write sales sheet ----
    sales_file = f"{output_prefix}_sales.csv"
    print(f"\n3. Writing sales sheet: {sales_file}")

    sales_headers = [
        'business_name', 'phone', 'website', 'has_website',
        'business_age', 'total_negative_reviews', 'avg_rating',
        'detected_issues', 'priority_score', 'review_excerpts',
        'pitch_line', 'recommended_solution'
    ]

    with open(sales_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=sales_headers)
        writer.writeheader()
        writer.writerows(sales_rows)

    # ---- Write summary ----
    summary_file = f"{output_prefix}_summary.csv"
    print(f"   Writing summary: {summary_file}")

    avg_priority = total_priority_sum / total_scored if total_scored else 0

    with open(summary_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['metric', 'value'])
        writer.writerow(['total_businesses_analyzed', len(sales_rows)])
        writer.writerow(['avg_priority_score', f"{avg_priority:.1f}"])
        writer.writerow(['---', '---'])
        writer.writerow(['pain_category', 'businesses_affected'])

        for cat in ['communication', 'execution', 'digital_presence',
                     'delivery_quality', 'pricing_trust', 'professionalism']:
            writer.writerow([cat, category_totals.get(cat, 0)])

    # ---- Print results ----
    print(f"\n{'=' * 60}")
    print("ANALYSIS COMPLETE")
    print(f"{'=' * 60}")
    print(f"\n   Total businesses:       {len(sales_rows)}")
    print(f"   Avg priority score:     {avg_priority:.1f}")
    print(f"   High priority (>60):    {sum(1 for r in sales_rows if r['priority_score'] > 60)}")
    print(f"   Medium priority (30-60):{sum(1 for r in sales_rows if 30 <= r['priority_score'] <= 60)}")
    print(f"   Low priority (<30):     {sum(1 for r in sales_rows if r['priority_score'] < 30)}")

    print(f"\n   Pain Point Breakdown:")
    for cat in ['communication', 'execution', 'digital_presence',
                 'delivery_quality', 'pricing_trust', 'professionalism']:
        count = category_totals.get(cat, 0)
        bar = '#' * min(count, 40)
        print(f"   {cat:20s}  {count:3d}  {bar}")

    print(f"\n   Output files:")
    print(f"   > Sales sheet:  {sales_file}")
    print(f"   > Summary:      {summary_file}")

    # Show top 5 leads
    print(f"\n{'=' * 60}")
    print("TOP 5 PRIORITY LEADS")
    print(f"{'=' * 60}")
    for i, row in enumerate(sales_rows[:5], 1):
        print(f"\n   #{i} {row['business_name']}")
        print(f"      Phone:    {row['phone'] or 'N/A'}")
        print(f"      Score:    {row['priority_score']}/100")
        print(f"      Issues:   {row['detected_issues']}")
        print(f"      Pitch:    {row['pitch_line']}")

    print(f"\n{'=' * 60}")
    print(f"Open {sales_file} and start calling!")
    print(f"{'=' * 60}\n")


# ============================================================
# CLI
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='Pain Point Analyzer - Generate sales intelligence from reviews',
        epilog='Example: python pain_point_analyzer.py kannur_reviews.csv kannur_event_planners.csv -o kannur'
    )

    parser.add_argument(
        'reviews_csv',
        help='Reviews CSV file (from pain_point_scraper.py)'
    )

    parser.add_argument(
        'businesses_csv',
        help='Original business CSV (from Google Maps scraper)'
    )

    parser.add_argument(
        '-o', '--output',
        default='leads',
        help='Output filename prefix (default: leads). Creates {prefix}_sales.csv and {prefix}_summary.csv'
    )

    args = parser.parse_args()

    try:
        analyze(args.reviews_csv, args.businesses_csv, args.output)
    except FileNotFoundError as e:
        print(f"\n[ERROR] File not found: {e}")
        print("Make sure both CSV files exist and paths are correct.")
        return 1
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
