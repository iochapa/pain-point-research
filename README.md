# Nigeria Pain Point Research Tool

An AI-powered market intelligence tool that automatically scans Nigerian forums, news sites, and social media to identify business opportunities, market gaps, pain points, and emerging trends.

## What It Does

Scrapes thousands of posts daily from 8 sources, sends each title to Claude AI for analysis, and generates a structured report of validated business opportunities in the Nigerian market.

## Sources

- **Nairaland** — 17 sections (Business, Health, Technology, Agriculture, etc.)
- **Reddit** — r/Nigeria, r/Lagos, r/africa, r/afroentrepreneurs
- **Google Trends** — Rising searches in Nigeria
- **BusinessDay, Punch, Vanguard** — Nigerian newspapers
- **Linda Ikeji Blog** — Nigeria's most popular blog
- **Quora** — Nigerian market gap questions via DuckDuckGo

## Output

Generates `opportunities.txt` with categorized findings:
- Pain Points
- Investment Opportunities
- Market Gaps
- Emerging Trends
- Recurring Themes (highest priority signals)

## Setup

```bash
python3 -m venv venv
venv/bin/pip install anthropic requests beautifulsoup4 python-dotenv pytrends
```

Create a `.env` file:
```
ANTHROPIC_API_KEY=your_key_here
```

## Usage

```bash
# Full run — scrape all sources and analyze new posts
venv/bin/python app.py

# Regenerate report only — no scraping, no API cost
venv/bin/python app.py --report-only
```

## Cost

Approximately **$0.50 per full run** using Claude Sonnet API (title-only analysis).

## Tech Stack

- Python 3.9+
- [Anthropic Claude API](https://anthropic.com) — opportunity analysis
- BeautifulSoup4 — web scraping
- pytrends — Google Trends data
- python-dotenv — environment config
