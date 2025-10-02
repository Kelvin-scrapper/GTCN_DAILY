# GTCN Daily Data Pipeline

Automated pipeline for downloading and mapping Google Trends data related to Taiwan-China geopolitical tensions.

## Overview

This project collects daily Google Trends data for 18 keywords related to Taiwan-China relations and formats them into a standardized GTCN (Geopolitical Taiwan-China News) data format.

## Files

- **orchestrator.py** - Main script that runs the entire pipeline
- **trends.py** - Downloads Google Trends data with rate limit evasion
- **map.py** - Maps and formats the downloaded data into GTCN format
- **requirements.txt** - Python dependencies

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run the entire pipeline:

```bash
python orchestrator.py
```

Or run individual scripts:

```bash
# Download trends data only
python trends.py

# Map existing data only
python map.py
```

## Keywords Tracked

1. Taiwan sovereignty
2. Taiwan independence
3. Taiwan
4. Taiwan war
5. China war
6. China military
7. Taiwan military
8. Taiwan invasion
9. Taiwan straits
10. Strategic ambiguity
11. Spratly Islands
12. China trade
13. China sanctions
14. China tariffs
15. China trade war
16. China boycott
17. China human rights
18. China entity list

## Output

- **trends_data/** - Folder containing individual CSV files for each keyword
- **MAPPED_GTCN_DATA.xlsx** - Final formatted Excel file with all data mapped to GTCN headers

## Configuration

Edit `trends.py` to modify:
- `TIMEFRAME` - Data collection period (default: past 3 months)
- `DELAY_MIN/MAX` - Request delays to avoid rate limits
- `GEO` - Geographic region (default: worldwide)

## Rate Limiting

The pipeline includes built-in rate limit evasion:
- Random delays (20-40s between requests)
- User agent rotation
- Exponential backoff on 429 errors
- Batch processing (5 keywords per request)
- Session refresh every 10 requests
