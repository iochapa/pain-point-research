# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
# Full run — scrapes all sources, analyzes new posts with Claude API, updates database
venv/bin/python app.py

# Regenerate report only — no scraping, no API cost
venv/bin/python app.py --report-only
```

## Setup

```bash
python3 -m venv venv
venv/bin/pip install anthropic requests beautifulsoup4 python-dotenv pytrends
```

Requires a `.env` file with `ANTHROPIC_API_KEY`.

## Architecture

Single-file app (`app.py`) with a linear pipeline:

1. **Fetch** — multiple `fetch_*` functions scrape posts/articles/listings from 8 sources into a unified post format `{id, title, section, url, source}`
2. **Deduplicate** — `seen_ids.txt` tracks all previously seen post IDs; new posts only
3. **Analyze** — each new post title is sent to Claude (`claude-sonnet-4-6`) which returns structured JSON classifying it as a Pain Point, Investment Opportunity, Market Gap, or Emerging Trend — or not an opportunity at all
4. **Store** — opportunities saved to `opportunities_db.json`; deduplicated by URL via `deduplicate_db()`
5. **Report** — `generate_report()` reads the full database, calls Claude once more to identify recurring themes, then writes `opportunities.txt`

## Data Sources

| Source | Fetch function |
|---|---|
| Nairaland (17 sections) | `fetch_section_posts()` |
| Reddit (6 subreddits) | `fetch_reddit_posts()` — uses public JSON API, no credentials needed |
| Google Trends Nigeria | `fetch_google_trends()` — uses `pytrends`, no API key needed |
| Punch / Vanguard / Linda Ikeji / BusinessDay | `fetch_news_posts()` — driven by `NEWS_SOURCES` list |
| Quora via DuckDuckGo | `fetch_quora_posts()` — searches `site:quora.com` via DuckDuckGo HTML |
| Jiji.ng / Jumia | `fetch_jiji_posts()`, `fetch_jumia_posts()` — currently returning 0 results (blocked) |

## Persistent State

- `seen_ids.txt` — all post IDs ever scraped; prevents re-analysis
- `opportunities_db.json` — all confirmed opportunities; deduplicated by URL
- `opportunities.txt` — human-readable report, regenerated each run

## Key Configuration

- `SECTIONS` — Nairaland sections to scrape
- `SUBREDDITS` — Reddit communities to pull from
- `NEWS_SOURCES` — list of news site URLs with source tags
- `GOOGLE_TRENDS_KEYWORDS` — seed keywords for Nigerian trending searches
- Model used: `claude-sonnet-4-6` for both post analysis and theme detection
