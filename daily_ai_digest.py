#!/usr/bin/env python3
"""Daily AI updates from the last 24 hours."""

from __future__ import annotations

import datetime as dt
import json
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


ARXIV_API = "https://export.arxiv.org/api/query"
DEFAULT_QUERY = "cat:cs.AI OR cat:cs.LG OR cat:cs.CL OR cat:cs.CV"


def fetch_arxiv_feed(query: str, max_results: int) -> str:
    params = {
        "search_query": query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": str(max_results),
    }
    url = f"{ARXIV_API}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8")


def parse_entries(feed_xml: str) -> list[dict[str, str]]:
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(feed_xml)
    entries: list[dict[str, str]] = []
    for entry in root.findall("atom:entry", ns):
        title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
        link = ""
        for link_el in entry.findall("atom:link", ns):
            if link_el.get("rel") == "alternate":
                link = link_el.get("href", "")
                break
        summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
        published = (entry.findtext("atom:published", default="", namespaces=ns) or "").strip()
        entries.append(
            {
                "title": title,
                "link": link,
                "summary": " ".join(summary.split()),
                "published": published,
            }
        )
    return entries


def filter_recent(entries: list[dict[str, str]], hours: int = 24) -> list[dict[str, str]]:
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)
    recent: list[dict[str, str]] = []
    for entry in entries:
        try:
            published_dt = dt.datetime.fromisoformat(entry["published"].replace("Z", "+00:00"))
        except ValueError:
            continue
        if published_dt >= cutoff:
            recent.append(entry)
    return recent


def render_markdown(entries: list[dict[str, str]]) -> str:
    if not entries:
        return "# Daily AI Update\n\nNo new AI papers found in the last 24 hours."

    lines = ["# Daily AI Update", "", f"Found {len(entries)} new AI papers in the last 24 hours.", ""]
    for entry in entries:
        lines.append(f"## {entry['title']}")
        if entry["link"]:
            lines.append(f"- Link: {entry['link']}")
        if entry["published"]:
            lines.append(f"- Published: {entry['published']}")
        if entry["summary"]:
            lines.append(f"- Summary: {entry['summary']}")
        lines.append("")
    return "\n".join(lines).strip()


def main() -> int:
    query = DEFAULT_QUERY
    max_results = 50
    output_format = "markdown"

    if "--help" in sys.argv:
        print(
            "Usage: daily_ai_digest.py [--query QUERY] [--max-results N] [--json]\n\n"
            "Default query targets arXiv cs.AI, cs.LG, cs.CL, cs.CV categories."
        )
        return 0

    if "--query" in sys.argv:
        idx = sys.argv.index("--query")
        if idx + 1 >= len(sys.argv):
            print("Missing value for --query", file=sys.stderr)
            return 1
        query = sys.argv[idx + 1]

    if "--max-results" in sys.argv:
        idx = sys.argv.index("--max-results")
        if idx + 1 >= len(sys.argv):
            print("Missing value for --max-results", file=sys.stderr)
            return 1
        max_results = int(sys.argv[idx + 1])

    if "--json" in sys.argv:
        output_format = "json"

    feed_xml = fetch_arxiv_feed(query, max_results)
    entries = parse_entries(feed_xml)
    recent_entries = filter_recent(entries, hours=24)

    if output_format == "json":
        print(json.dumps(recent_entries, indent=2))
    else:
        print(render_markdown(recent_entries))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
