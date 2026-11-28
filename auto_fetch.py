import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

# Bing RSS indexes actual public Facebook groups and Marketplace posts in Swat
SEARCH_FEEDS = [
    "https://bing.com",
    "https://bing.com",
    "https://bing.com"
]

def fetch_automatic_listings():
    listings = []
    seen_links = set()

    for feed_url in SEARCH_FEEDS:
        try:
            req = urllib.request.Request(feed_url, headers={"User-Agent": "Mozilla/5.0"})
            xml_data = urllib.request.urlopen(req, timeout=15).read()
            root = ET.fromstring(xml_data)

            for item in root.findall("./channel/item"):
                title = item.find("title").text if item.find("title") is not None else ""
                desc = item.find("description").text if item.find("description") is not None else ""
                link = item.find("link").text if item.find("link") is not None else ""

                if link and link not in seen_links:
                    seen_links.add(link)
                    listings.append({
                        "title": title,
                        "post_details": desc,
                        "facebook_link": link,
                        "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
                    })
        except Exception as e:
            print(f"Error fetching {feed_url}: {e}")

    if listings:
        with open("cars.json", "w", encoding="utf-8") as f:
            json.dump(listings, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(listings)} real Facebook listings to cars.json")

if __name__ == "__main__":
    fetch_automatic_listings()
