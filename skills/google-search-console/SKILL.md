---
name: google-search-console
description: Interface with Google Search Console (GSC) to retrieve performance data, inspect URLs, and analyze search traffic. Requires configured google-credentials.json.
---

# Google Search Console (GSC)

## Overview

This skill allows you to interact with Google Search Console data directly. It uses the configured service account credentials to fetch search performance metrics, inspect URL indexing status, and identify crawling issues.

## Prerequisites

- **Credentials**: A valid `google-credentials.json` file must be present in the workspace root.
- **Access**: The service account email must be added as a user to the GSC property you want to query.

## Capabilities

### 1. Performance Data
- **Search Analytics**: specific queries, pages, countries, and devices.
- **Metrics**: Clicks, Impressions, CTR, and Average Position.
- **Date Ranges**: Custom date ranges for analysis.

### 2. URL Inspection
- **Index Status**: Check if a URL is indexed by Google.
- **Mobile Usability**: Verify if the page is mobile-friendly.
- **Rich Results**: Check for valid structured data.

### 3. Sitemaps
- **Status List**: List submitted sitemaps and their current processing status.
- **Submission**: Submit a new sitemap URL.

## Usage Examples

### Python Script Integration

This skill works best when combined with `gsc_analysis.py` or `analyze_traffic.py` in your workspace.

**Example Task:**
"Run a GSC report for the last 30 days for property 'https://example.com' and show me the top 10 queries by clicks."

**Corresponding Action:**
The agent will execute the appropriate Python script using the credentials to fetch and display the data.

## Scripts

The following scripts in your workspace support this skill:
- `gsc_analysis.py`: Main script for fetching GSC data.
- `analyze_traffic.py`: Advanced analysis of traffic trends.

## Safety & Security

- Do not output full raw JSON dumps of sensitive data unless requested.
- Summarize findings in easy-to-read tables or bullet points.
