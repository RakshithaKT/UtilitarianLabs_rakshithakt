"""
Facebook Comments Scraper via Bright Data API
==============================================
This script:
1. Extracts all Facebook post URLs from your existing Facebook_posts_5.json
2. Filters out non-MLA test data (LeBron, Lady Gaga, Samsung, etc.)
3. Sends them to Bright Data's Web Scraper API to collect comments
4. Polls for results and saves them as JSON

SETUP:
------
1. pip install requests
2. Go to https://brightdata.com/cp/scrapers
3. Find or create a "Facebook Comments" collector
4. Copy the dataset_id (looks like "gd_xxxxxxxxxxxx") from the API tab
5. Get your API key from https://brightdata.com/cp/setting (API Token section)
6. Fill in the two values below

USAGE:
------
python scrape_fb_comments.py
"""

import json
import requests
import time
import os
import sys
from datetime import datetime

# ============================================================
# >>>>>>> FILL THESE IN <<<<<<<
# ============================================================
API_KEY = "YOUR_BRIGHT_DATA_API_KEY_HERE"
DATASET_ID = "YOUR_FACEBOOK_COMMENTS_DATASET_ID_HERE"
# ============================================================

# File paths
INPUT_FILE = "Facebook_posts_5.json"
OUTPUT_DIR = "fb_comments_output"

# MLAs to keep (exclude test/sample data)
MLA_PAGES = {
    "Dr. Somendra Tomar",
    "Atul Pradhan",
    "Shahid Manzoor",
    "HAJI GHULAM MUHAMMAD",
    # Note: "Dinesh Karthik" in your data is labeled as "Athlete" 
    # — check if this is actually Dinesh Khatik (MLA) or test data.
    # Uncomment the next line if it's a real MLA:
    # "Dinesh Karthik",
}

# Bright Data API endpoints
BASE_URL = "https://api.brightdata.com/datasets/v3"
TRIGGER_URL = f"{BASE_URL}/trigger"
PROGRESS_URL = f"{BASE_URL}/progress"
SNAPSHOT_URL = f"{BASE_URL}/snapshot"

# Batch size for async API (Bright Data recommends batches)
BATCH_SIZE = 50


def load_post_urls():
    """Extract Facebook post URLs for MLA pages only."""
    print(f"\n📂 Loading posts from {INPUT_FILE}...")
    
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    urls_by_mla = {}
    skipped = {}
    
    for post in data:
        page_name = post.get("page_name", "Unknown")
        url = post.get("url", "")
        num_comments = post.get("num_comments", 0)
        
        if page_name in MLA_PAGES:
            if page_name not in urls_by_mla:
                urls_by_mla[page_name] = []
            # Only scrape posts that actually have comments
            if url and num_comments > 0:
                urls_by_mla[page_name].append({
                    "url": url,
                    "num_comments": num_comments
                })
        else:
            skipped[page_name] = skipped.get(page_name, 0) + 1
    
    # Print summary
    total_urls = 0
    total_expected_comments = 0
    print("\n✅ MLA posts with comments to scrape:")
    print("-" * 60)
    for mla, posts in urls_by_mla.items():
        count = len(posts)
        comments = sum(p["num_comments"] for p in posts)
        total_urls += count
        total_expected_comments += comments
        print(f"  {mla}: {count} posts ({comments:,} total comments)")
    
    print(f"\n  📊 Total: {total_urls} posts | ~{total_expected_comments:,} comments to scrape")
    
    if skipped:
        print(f"\n⏭️  Skipped non-MLA pages: {skipped}")
    
    return urls_by_mla


def trigger_scrape(urls):
    """
    Trigger an async scraping job on Bright Data.
    Returns the snapshot_id to track progress.
    """
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Format payload — each URL is a dict with "url" key
    payload = [{"url": u} for u in urls]
    
    params = {
        "dataset_id": DATASET_ID,
        "format": "json",
        "type": "discover_new",
        "discover_by": "url",
    }
    
    response = requests.post(
        TRIGGER_URL,
        headers=headers,
        params=params,
        json=payload
    )
    
    if response.status_code in (200, 201):
        result = response.json()
        snapshot_id = result.get("snapshot_id")
        print(f"  ✅ Job triggered! Snapshot ID: {snapshot_id}")
        return snapshot_id
    else:
        print(f"  ❌ Error triggering scrape: {response.status_code}")
        print(f"     Response: {response.text}")
        
        # Common error handling
        if response.status_code == 401:
            print("\n  🔑 Check your API_KEY — it may be invalid or expired.")
        elif response.status_code == 404:
            print("\n  🔍 Check your DATASET_ID — it may be incorrect.")
            print("     Go to https://brightdata.com/cp/scrapers and find the correct ID.")
        
        return None


def check_progress(snapshot_id):
    """Check the progress of a scraping job."""
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    response = requests.get(
        f"{PROGRESS_URL}/{snapshot_id}",
        headers=headers
    )
    
    if response.status_code == 200:
        return response.json()
    return None


def download_results(snapshot_id, output_file):
    """Download completed scraping results."""
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    response = requests.get(
        f"{SNAPSHOT_URL}/{snapshot_id}",
        headers=headers,
        params={"format": "json"}
    )
    
    if response.status_code == 200:
        data = response.json()
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  💾 Saved {len(data)} results to {output_file}")
        return data
    else:
        print(f"  ❌ Error downloading: {response.status_code} - {response.text}")
        return None


def wait_for_completion(snapshot_id, mla_name, poll_interval=30, max_wait=1800):
    """Poll for job completion with progress updates."""
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        progress = check_progress(snapshot_id)
        
        if progress is None:
            print(f"  ⚠️  Could not check progress, retrying in {poll_interval}s...")
        else:
            status = progress.get("status", "unknown")
            
            if status == "ready":
                print(f"  ✅ {mla_name}: Job complete!")
                return True
            elif status == "failed":
                print(f"  ❌ {mla_name}: Job failed! Details: {progress}")
                return False
            else:
                # Show progress percentage if available
                pct = progress.get("progress", "?")
                elapsed = int(time.time() - start_time)
                print(f"  ⏳ {mla_name}: Status={status}, Progress={pct}, Elapsed={elapsed}s")
        
        time.sleep(poll_interval)
    
    print(f"  ⏰ {mla_name}: Timed out after {max_wait}s")
    return False


def main():
    # Validate config
    if API_KEY == "YOUR_BRIGHT_DATA_API_KEY_HERE":
        print("❌ ERROR: Please set your API_KEY at the top of this script!")
        print("   Get it from: https://brightdata.com/cp/setting")
        sys.exit(1)
    
    if DATASET_ID == "YOUR_FACEBOOK_COMMENTS_DATASET_ID_HERE":
        print("❌ ERROR: Please set your DATASET_ID at the top of this script!")
        print("   Get it from: https://brightdata.com/cp/scrapers")
        print("   Look for 'Facebook Comments' collector → API tab → dataset_id")
        sys.exit(1)
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Load URLs
    urls_by_mla = load_post_urls()
    
    if not urls_by_mla:
        print("❌ No MLA posts found to scrape!")
        sys.exit(1)
    
    # Confirm before proceeding (scraping costs credits)
    print(f"\n{'='*60}")
    print("⚠️  This will use your Bright Data credits to scrape comments.")
    confirm = input("   Proceed? (yes/no): ").strip().lower()
    if confirm not in ("yes", "y"):
        print("Aborted.")
        sys.exit(0)
    
    # Process each MLA
    all_snapshots = []
    
    for mla_name, posts in urls_by_mla.items():
        print(f"\n{'='*60}")
        print(f"🔄 Processing: {mla_name} ({len(posts)} posts)")
        print("=" * 60)
        
        urls = [p["url"] for p in posts]
        
        # Batch URLs if too many
        for batch_idx in range(0, len(urls), BATCH_SIZE):
            batch = urls[batch_idx:batch_idx + BATCH_SIZE]
            batch_num = (batch_idx // BATCH_SIZE) + 1
            total_batches = (len(urls) + BATCH_SIZE - 1) // BATCH_SIZE
            
            print(f"\n  📦 Batch {batch_num}/{total_batches} ({len(batch)} URLs)")
            
            snapshot_id = trigger_scrape(batch)
            
            if snapshot_id:
                all_snapshots.append({
                    "mla": mla_name,
                    "snapshot_id": snapshot_id,
                    "batch_num": batch_num,
                    "url_count": len(batch)
                })
            
            # Small delay between batches
            if batch_idx + BATCH_SIZE < len(urls):
                time.sleep(2)
    
    if not all_snapshots:
        print("\n❌ No jobs were successfully triggered. Check your API key and dataset ID.")
        sys.exit(1)
    
    # Save snapshot IDs for reference
    snapshots_file = os.path.join(OUTPUT_DIR, "snapshot_ids.json")
    with open(snapshots_file, "w") as f:
        json.dump(all_snapshots, f, indent=2)
    print(f"\n📋 Snapshot IDs saved to {snapshots_file}")
    
    # Wait and download results
    print(f"\n{'='*60}")
    print("⏳ Waiting for all jobs to complete...")
    print("=" * 60)
    
    for job in all_snapshots:
        mla = job["mla"]
        sid = job["snapshot_id"]
        batch = job["batch_num"]
        
        safe_name = mla.replace(" ", "_").replace(".", "")
        output_file = os.path.join(
            OUTPUT_DIR, 
            f"comments_{safe_name}_batch{batch}.json"
        )
        
        success = wait_for_completion(sid, f"{mla} (batch {batch})")
        
        if success:
            download_results(sid, output_file)
    
    # Final summary
    print(f"\n{'='*60}")
    print("🎉 DONE! Check the output files in:")
    print(f"   {os.path.abspath(OUTPUT_DIR)}/")
    print("=" * 60)
    
    # List output files
    for f in os.listdir(OUTPUT_DIR):
        if f.endswith(".json") and f != "snapshot_ids.json":
            fpath = os.path.join(OUTPUT_DIR, f)
            size = os.path.getsize(fpath)
            print(f"   📄 {f} ({size:,} bytes)")


if __name__ == "__main__":
    main()
