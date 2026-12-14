import feedparser
import httpx
import re

FEEDS = {
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
    "BleepingComputer": "https://www.bleepingcomputer.com/feed/",
    "KrebsOnSecurity": "https://krebsonsecurity.com/feed/"
}


def fetch_news(limit=5):
    results = []
    seen = set()

    for source, url in FEEDS.items():
        response = httpx.get(
            url, timeout=15, follow_redirects=True
        )
        response.raise_for_status()
        feed = feedparser.parse(response.content)

        for entry in feed.entries[:limit]:
            link = entry.get("link", "")
            if link in seen:
                continue
            seen.add(link)

            content = entry.title + " " + entry.get("summary", "")
            cves = re.findall(
                r"CVE-\d{4}-\d{4,}", content.upper()
            )

            results.append({
                "source": source,
                "title": entry.title,
                "link": link,
                "published": entry.get("published"),
                "cves": sorted(set(cves))
            })

    return results