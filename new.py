"""
Google Trends scraper using pytrends API with rate limit evasion
Features: Random delays, user agent rotation, batching, exponential backoff
"""

from pytrends.request import TrendReq
import pandas as pd
import time
import os
import random
from datetime import datetime

# ============================================================================
# CONFIGURATION - Optimized for Rate Limit Avoidance
# ============================================================================
DELAY_MIN = 20              # Minimum seconds between requests
DELAY_MAX = 40              # Maximum seconds between requests
RETRY_BASE_DELAY = 60       # Base seconds for exponential backoff
MAX_RETRIES = 3             # Maximum retry attempts
BATCH_SIZE = 5              # Keywords per request (max 5 for Google Trends)
SESSION_REFRESH = 10        # Refresh session every N requests
OUTPUT_FOLDER = "trends_data"

# Google Trends Parameters
TIMEFRAME = 'today 3-m'     # Past 90 days
GEO = ''                    # Worldwide
CATEGORY = 0                # All categories
GPROP = ''                  # Web Search
# ============================================================================

# Rotate through different user agents
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
]

def setup_pytrends():
    """Setup pytrends with rotating user agent"""
    user_agent = random.choice(USER_AGENTS)
    pytrends = TrendReq(
        hl='en-US',
        tz=360,
        timeout=(10, 25),
        requests_args={'headers': {'User-Agent': user_agent}}
    )
    return pytrends

def random_delay(min_seconds=DELAY_MIN, max_seconds=DELAY_MAX):
    """Sleep for a random amount of time"""
    delay = random.uniform(min_seconds, max_seconds)
    print(f"  ⏱️  Waiting {delay:.1f}s...")
    time.sleep(delay)

def download_batch_data(pytrends, keywords_batch, timeframe='today 5-y', geo='', category=0, gprop='', retry_count=0):
    """Download trend data for multiple keywords (up to 5) with retry logic"""
    try:
        if retry_count > 0:
            print(f"\n  🔄 Retry {retry_count}/{MAX_RETRIES} for batch: {', '.join(keywords_batch)}")
        else:
            print(f"\n📊 Fetching batch: {', '.join(keywords_batch)}")
            print(f"  Settings: Timeframe={timeframe}, Geo={geo or 'Worldwide'}, Category={category or 'All'}")

        # Build payload for batch
        pytrends.build_payload(
            kw_list=keywords_batch,
            cat=category,
            timeframe=timeframe,
            geo=geo,
            gprop=gprop
        )

        # Get interest over time
        interest_over_time = pytrends.interest_over_time()

        if interest_over_time.empty:
            print(f"  ⚠️  No data available for this batch")
            return None

        # Get date range
        if not interest_over_time.empty and len(interest_over_time) > 0:
            start_date = interest_over_time.index[0].strftime('%Y-%m-%d')
            end_date = interest_over_time.index[-1].strftime('%Y-%m-%d')
            print(f"  📅 Data period: {start_date} to {end_date}")

        return interest_over_time

    except Exception as e:
        error_msg = str(e)

        # Check if it's a 429 rate limit error with exponential backoff
        if "429" in error_msg and retry_count < MAX_RETRIES:
            wait_time = RETRY_BASE_DELAY * (2 ** retry_count)  # 60s, 120s, 240s
            print(f"  ⛔ Rate limited (429). Exponential backoff: waiting {wait_time}s...")
            time.sleep(wait_time)
            return download_batch_data(pytrends, keywords_batch, timeframe, geo, category, gprop, retry_count + 1)
        else:
            print(f"  ❌ Error: {error_msg}")
            return None

def save_batch_results(interest_over_time, keywords_batch):
    """Save each keyword's data from batch to separate CSV files with metadata"""
    saved_count = 0
    
    for keyword in keywords_batch:
        if keyword in interest_over_time.columns:
            # Extract data for this keyword
            keyword_data = interest_over_time[[keyword]].copy()
            
            # Add metadata columns
            keyword_data['downloaded_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            keyword_data['keyword'] = keyword
            
            # Get the most recent data point date (this tells us data freshness)
            latest_data_date = keyword_data.index[-1].strftime('%Y-%m-%d %H:%M:%S')
            keyword_data['latest_data_point'] = latest_data_date
            
            # Save to CSV
            filename = f"{keyword.replace(' ', '_')}.csv"
            filepath = os.path.join(OUTPUT_FOLDER, filename)
            keyword_data.to_csv(filepath)
            
            print(f"  ✅ Saved: {filename}")
            print(f"     └─ Latest data point: {latest_data_date}")
            saved_count += 1
        else:
            print(f"  ⚠️  No data for: {keyword}")
    
    return saved_count

def create_metadata_summary(search_terms, successful, failed):
    """Create a metadata file tracking when data was collected and freshness"""
    metadata = {
        'script_run_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_keywords': len(search_terms),
        'successful_downloads': successful,
        'failed_downloads': failed,
        'timeframe': TIMEFRAME,
        'geo': GEO or 'Worldwide',
        'category': CATEGORY,
        'gprop': GPROP or 'Web Search'
    }
    
    # Read each CSV to find the latest data point across all keywords
    latest_points = []
    for term in search_terms:
        filename = f"{term.replace(' ', '_')}.csv"
        filepath = os.path.join(OUTPUT_FOLDER, filename)
        
        if os.path.exists(filepath):
            try:
                df = pd.read_csv(filepath, index_col=0, parse_dates=True)
                if not df.empty:
                    latest_point = df.index[-1]
                    latest_points.append({
                        'keyword': term,
                        'latest_data_point': latest_point.strftime('%Y-%m-%d %H:%M:%S'),
                        'data_age_hours': (datetime.now() - latest_point).total_seconds() / 3600
                    })
            except Exception as e:
                print(f"  ⚠️  Could not read {filename}: {e}")
    
    # Save metadata
    metadata_df = pd.DataFrame([metadata])
    metadata_file = os.path.join(OUTPUT_FOLDER, '_metadata_summary.csv')
    metadata_df.to_csv(metadata_file, index=False)
    
    # Save freshness report
    if latest_points:
        freshness_df = pd.DataFrame(latest_points)
        freshness_file = os.path.join(OUTPUT_FOLDER, '_data_freshness.csv')
        freshness_df.to_csv(freshness_file, index=False)
        
        # Print freshness summary
        avg_age = freshness_df['data_age_hours'].mean()
        print(f"\n📅 DATA FRESHNESS:")
        print(f"  Average data age: {avg_age:.1f} hours old")
        print(f"  Most recent data point: {freshness_df['latest_data_point'].max()}")
        print(f"  Oldest data point: {freshness_df['latest_data_point'].min()}")
        print(f"  Freshness report saved: _data_freshness.csv")
    
    print(f"  Metadata saved: _metadata_summary.csv")


def main():
    """Main function with batching and smart rate limit avoidance"""
    # Search terms
    search_terms = [
        "taiwan sovereignty",
        "taiwan independence",
        "taiwan",
        "taiwan war",
        "china war",
        "china military",
        "taiwan military",
        "taiwan invasion",
        "taiwan straits",
        "strategic ambiguity",
        "spratly islands",
        "china trade",
        "china sanctions",
        "china tariffs",
        "china trade war",
        "china boycott",
        "china human rights",
        "china entity list"
    ]

    # Create output folder
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    print("="*70)
    print("🚀 Google Trends Data Downloader (Rate Limit Optimized)")
    print(f"📝 Total terms: {len(search_terms)}")
    print(f"📦 Batch size: {BATCH_SIZE} keywords per request")
    print(f"⏱️  Random delay: {DELAY_MIN}-{DELAY_MAX}s between requests")
    print("="*70)

    # Setup pytrends
    pytrends = setup_pytrends()

    # Process in batches
    successful = 0
    failed = 0
    total_batches = (len(search_terms) + BATCH_SIZE - 1) // BATCH_SIZE
    request_count = 0

    for batch_num in range(0, len(search_terms), BATCH_SIZE):
        batch = search_terms[batch_num:batch_num + BATCH_SIZE]
        current_batch = (batch_num // BATCH_SIZE) + 1
        
        print(f"\n{'='*70}")
        print(f"Batch [{current_batch}/{total_batches}]")
        print(f"{'='*70}")

        # Refresh session periodically
        request_count += 1
        if request_count % SESSION_REFRESH == 0:
            print("  🔄 Refreshing session and user agent...")
            pytrends = setup_pytrends()
            random_delay(5, 15)

        # Download batch
        result = download_batch_data(
            pytrends,
            batch,
            timeframe=TIMEFRAME,
            geo=GEO,
            category=CATEGORY,
            gprop=GPROP
        )

        # Save results
        if result is not None:
            saved = save_batch_results(result, batch)
            successful += saved
            failed += (len(batch) - saved)
        else:
            failed += len(batch)

        # Random delay between batches (except for last batch)
        if current_batch < total_batches:
            random_delay()

    # Summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📁 Data saved in: {OUTPUT_FOLDER}/")
    print(f"🕐 Downloaded at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    # Create metadata summary file
    create_metadata_summary(search_terms, successful, failed)

if __name__ == "__main__":
    main()