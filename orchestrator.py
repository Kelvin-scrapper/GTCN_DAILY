"""
Orchestrator script to run Google Trends data collection and mapping
Runs trends.py then map.py in sequence
"""

import subprocess
import sys
import os
from datetime import datetime

def run_script(script_name, description):
    """Run a Python script and handle errors"""
    print("\n" + "="*80)
    print(f"[RUN] {description}")
    print("="*80)

    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), script_name)

    if not os.path.exists(script_path):
        print(f"[ERROR] Error: {script_name} not found at {script_path}")
        return False

    try:
        result = subprocess.run(
            [sys.executable, script_path],
            check=True
        )

        print(f"[OK] {description} completed successfully")
        return True

    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Error running {script_name}")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error: {str(e)}")
        return False

def rename_trends_folder():
    """Rename trends_d0wnloads to trends_data if it exists"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    downloads_folder = os.path.join(script_dir, 'trends_d0wnloads')
    data_folder = os.path.join(script_dir, 'trends_data')

    if os.path.exists(downloads_folder):
        print("\n" + "="*80)
        print("[RENAME] Renaming trends_d0wnloads to trends_data...")
        print("="*80)

        # Remove existing trends_data if it exists
        if os.path.exists(data_folder):
            import shutil
            print(f"  Removing existing {data_folder}...")
            shutil.rmtree(data_folder)

        # Rename
        os.rename(downloads_folder, data_folder)
        print(f"  [OK] Renamed: {downloads_folder} -> {data_folder}")
        return True

    return False

def main():
    """Main orchestrator function"""
    start_time = datetime.now()

    print("="*80)
    print("GTCN DAILY DATA ORCHESTRATOR")
    print("="*80)
    print(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nThis script will:")
    print("  1. Download Google Trends data (trends.py)")
    print("  2. Rename output folder to trends_data")
    print("  3. Map and format the data (map.py)")
    print("="*80)

    # Step 1: Run trends.py to download data
    if not run_script("trends.py", "Step 1: Downloading Google Trends data"):
        print("\n[ERROR] Failed at Step 1. Stopping.")
        return

    # Step 2: Rename folder
    rename_trends_folder()

    # Step 3: Run map.py to process and map data
    if not run_script("map.py", "Step 2: Mapping and formatting data"):
        print("\n[ERROR] Failed at Step 2. Stopping.")
        return

    # Success summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print("\n" + "="*80)
    print("ALL TASKS COMPLETED SUCCESSFULLY!")
    print("="*80)
    print(f"Total duration: {duration:.1f} seconds")
    print(f"Completed at: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nOutput files:")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(script_dir, 'MAPPED_GTCN_DATA.xlsx')
    trends_folder = os.path.join(script_dir, 'trends_data')

    print(f"  [FOLDER] Raw CSV files: {trends_folder}/")
    print(f"  [FILE] Final Excel file: {output_file}")
    print("="*80)

if __name__ == "__main__":
    main()
