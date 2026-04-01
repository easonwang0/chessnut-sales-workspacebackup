---
name: chessnut-seo-tools
description: Complete SEO toolkit leveraging GA4, GSC, Brave Search API, and SerpApi for Chessnut. Use when the user asks for SEO audits, keyword tracking, competitor ranking analysis, or traffic drop diagnosis. Automatically loads configured credentials explicitly tied to the chessnut-analytics project.
---

# Chessnut SEO Tools

This skill aggregates internal analytics (Google Analytics 4, Google Search Console) and external search environments (Brave API, SerpApi) to perform comprehensive SEO audits, track competitor rankings (GoChess, ChessUp), and diagnose traffic anomalies.

## Setup Requirements

This skill relies on pre-configured credentials in the workspace:
1. **Google Credentials**: `~/.openclaw/workspace/google-credentials.json` (Service account: `openclaw-analytics@chessnut-analytics.iam.gserviceaccount.com`). Used for both GSC and GA4.
2. **GA4 Property ID**: `270831849`
3. **Environment Variables**:
   - `SERPAPI_KEY` (Required for Google Search ranking extraction)
   - `BRAVE_API_KEY` (Required for general search scraping)

## When to use this skill

1. **Traffic Health Check**: Fetching active users, page views, and bounce rates via GA4.
2. **Keyword Position Tracking**: Checking where specific pages rank on Google via GSC or SerpApi.
3. **Competitor SERP Analysis**: Using SerpApi to extract competitor (e.g., ChessUp, GoChess) paid ads or organic search strategies.
4. **Content Gap Identification**: Correlating low-conversion pages in GA4 with ranking data from GSC.

## Utility Scripts Included

The skill directory `scripts/` contains ready-to-use Python scripts:

- `fetch_ga4.py`: Get basic GA4 metrics (Active users, Sessions) for the past 7/30 days. Uses the `google-analytics-data` library.
- `fetch_serp.py`: Get organic search results and Ads using SerpApi.

## Usage Examples

**To get GA4 active users:**
```bash
python3 scripts/fetch_ga4.py --days 30
```

**To check Google Rankings via SerpApi:**
```bash
python3 scripts/fetch_serp.py "chessnut evo"
```
