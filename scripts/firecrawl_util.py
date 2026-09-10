#!/usr/bin/env python3
"""Firecrawl utility for web scraping and search.

Usage:
    export FIRECRAWL_API_KEY="your-key-here"
    python firecrawl_util.py search "query" [limit]
    python firecrawl_util.py scrape "https://example.com"
    python firecrawl_util.py crawl "https://example.com" [limit]
"""

import json
import sys
import os

FIRECRAWL_API_KEY = os.environ.get("FIRECRAWL_API_KEY", "")


def get_client():
    from firecrawl import FirecrawlApp

    if not FIRECRAWL_API_KEY:
        print("ERROR: Set FIRECRAWL_API_KEY environment variable")
        sys.exit(1)
    return FirecrawlApp(api_key=FIRECRAWL_API_KEY)


def search_web(query: str, limit: int = 5) -> dict:
    app = get_client()
    result = app.search(query, limit=limit)
    if hasattr(result, "model_dump"):
        return result.model_dump()
    return result


def scrape_url(url: str) -> dict:
    app = get_client()
    result = app.scrape_url(url)
    if hasattr(result, "model_dump"):
        return result.model_dump()
    return result


def crawl_site(url: str, limit: int = 10) -> list:
    app = get_client()
    result = app.crawl_url(url, limit=limit)
    if hasattr(result, "model_dump"):
        return result.model_dump()
    return result


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python firecrawl_util.py search <query> [limit]")
        print("  python firecrawl_util.py scrape <url>")
        print("  python firecrawl_util.py crawl <url> [limit]")
        print()
        print("Environment:")
        print("  export FIRECRAWL_API_KEY='your-key'")
        sys.exit(1)

    action = sys.argv[1]
    target = sys.argv[2]
    extra = int(sys.argv[3]) if len(sys.argv) > 3 else 5

    if action == "search":
        result = search_web(target, limit=extra)
        print(json.dumps(result, indent=2, default=str))
    elif action == "scrape":
        result = scrape_url(target)
        print(json.dumps(result, indent=2, default=str))
    elif action == "crawl":
        result = crawl_site(target, limit=extra)
        print(json.dumps(result, indent=2, default=str))
    else:
        print(f"Unknown action: {action}")
        sys.exit(1)
