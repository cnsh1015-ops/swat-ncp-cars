import json
import re
import urllib.parse
import urllib.request
from datetime import datetime

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

def fetch_ddg_facebook_links():
    queries = [
        "site:facebook.com NCP cars Swat for sale",
        "site:://facebook.com Swat NCP cars Mingora"
    ]
    results = []
    seen = set()

    for q in queries:
        try:
            url = f"https://duckduckgo.com{urllib.parse.quote(q)}"
            req = urllib.request.Request(url, headers=HEADERS)
            html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")

            # Extract result links and titles from DuckDuckGo HTML
            matches = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
            snippets = re.findall(r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', html, re.S)

            for i, (raw_href, raw_title) in enumerate(matches):
                clean_title = re.sub(r"<.*?>", "", raw_title).strip()
                clean_desc = re.sub(r"<.*?>", "", snippets[i]).strip() if i < len(snippets) else ""
                # Extract actual URL from DuckDuckGo redirect if present
                parsed = urllib.parse.parse_qs(urllib.parse.urlparse(raw_href).query)
                final_url = parsed.get("uddg", [raw_href])[0]

                if "facebook.com" in final_url and final_url not in seen:
                    seen.add(final_url)
                    results.append({
                        "title": clean_title,
                        "details": clean_desc,
                        "source_link": final_url,
                        "source": "Facebook (Public Search)",
                        "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
                    })
        except Exception as e:
            print(f"DDG fetch error for {q}: {e}")
    return results

def fetch_northwheels_swat():
    results = []
    try:
        url = "https://northwheels.pk"
        req = urllib.request.Request(url, headers=HEADERS)
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")

        # Extract car listing links and titles from NorthWheels Swat NCP page
        cards = re.findall(r'<a[^>]+href="(https://www\.northwheels\.pk/car/[^"]+)"[^>]*>(.*?)</a>', html, re.S)
        seen = set()
        for link, raw_text in cards:
            text = " ".join(re.sub(r"<.*?>", " ", raw_text).split())
            if len(text) > 10 and link not in seen:
                seen.add(link)
                results.append({
                    "title": text,
                    "details": "Listed on NorthWheels Swat NCP section",
                    "source_link": link,
                    "source": "NorthWheels Swat NCP",
                    "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
                })
    except Exception as e:
        print(f"NorthWheels fetch error: {e}")
    return results

def main():
    all_listings = fetch_ddg_facebook_links() + fetch_northwheels_swat()
    print(f"Total fetched listings: {len(all_listings)}")

    if all_listings:
        with open("cars.json", "w", encoding="utf-8") as f:
            json.dump(all_listings, f, ensure_ascii=False, indent=2)
        print("Updated cars.json successfully!")
    else:
        print("No new listings returned; keeping existing cars.json.")

if __name__ == "__main__":
    main()
