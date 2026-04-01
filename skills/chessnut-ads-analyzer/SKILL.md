---
name: chessnut-ads-analyzer
description: Read-only Ad intelligence analyzer for Chessnut's Google Ads and Meta Ads. Use to query ad performance (impressions, clicks, spend, ROAS, search terms) and diagnose ad accounts without making mutative changes. It automatically loads existing Google Ads API credentials configured in the workspace.
---

# Chessnut Ads Analyzer

This skill acts as a read-only data analyst for Chessnut's ad accounts across Google and Meta. It safely pulls performance metrics (costs, ROAS, CPA, converting search terms) to provide actionable insights derived through marketing frameworks. 

**Strict Rule:** This skill and its scripts are strictly restricted to reading operations (`SearchGoogleAdsRequest`, `read_insights`). It will never mutate, pause, or change budgets on live campaigns.

## Setup & Credentials

### Google Ads Configuration
A `google-ads.yaml` file exists in the workspace containing:
- Given Customer ID: `2000510629`
- Validated via OAuth (Client ID, Secret, Refresh Token) & Developer Token.

### Meta Ads Configuration (Pending)
Meta integration is ready in code but requires environment variables to be set by the user:
- `META_AD_ACCOUNT_ID`
- `META_ACCESS_TOKEN`

## When to use this skill
- When the user asks "How are my ads doing?" or "What's the ROAS of my recent campaigns?"
- When a user wants to check which Google Ads campaigns are burning money without conversions.
- When generating a daily/weekly ad performance report across platforms.
- Finding negative keyword opportunities (via Search Term Reports).

## Utility Scripts Included

The `scripts/` folder contains standalone scripts to interact with the underlying APIs.

### 1. `fetch_google_ads_summary.py`
Gets a 7-day high-level summary of active campaigns, their spend, clicks, and ROAS.
```bash
python3 scripts/fetch_google_ads_summary.py
```

### 2. `fetch_meta_ads_summary.py` (Pending User Tokens)
Will pull parallel campaign data from Facebook/Meta using Graph API.
```bash
python3 scripts/fetch_meta_ads_summary.py
```
