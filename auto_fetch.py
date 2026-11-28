import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

# Automatically searches public Google News/Web RSS feeds for fresh Swat NCP Facebook posts
RSS_FEEDS = [
    "https://google.com",
    "https://google.com"
]

def fetch_automatic_listings():
    listings = []
    seen_links = set()

    for feed_url in RSS_FEEDS:
        try:
            req = urllib.request.Request(feed_url, headers={"User-Agent": "Mozilla/5.0"})
            xml_data = urllib.request.urlopen(req, timeout=15).read()
            root = ET.fromstring(xml_data)

            for item in root.findall("./channel/item"):
                title = item.find("title").text if item.find("title") is not None else ""
                link = item.find("link").text if item.find("link") is not None else ""
                pub_date = item.find("pubDate").text if item.find("pubDate") is not None else ""

                if link and link not in seen_links:
                    seen_links.add(link)
                    listings.append({
                        "post_summary": title,
                        "facebook_link": link,
                        "posted_date": pub_date,
                        "fetched_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
                    })
        except Exception as e:
            print(f"Error fetching {feed_url}: {e}")

    # Only overwrite cars.json if new posts were found
    if listings:
        with open("cars.json", "w", encoding="utf-8") as f:
            json.dump(listings, f, ensure_ascii=False, indent=2)
        print(f"Successfully updated cars.json with {len(listings)} listings.")

if __name__ == "__main__":
    fetch_automatic_listings()
