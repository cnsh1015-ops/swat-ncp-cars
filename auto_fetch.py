import json
from datetime import datetime
from playwright.sync_api import sync_playwright

def scrape_live_swat_cars():
    listings = []
    seen = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        page = context.new_page()

        # 1. Scrape real Swat car listings from OLX Pakistan (Swat / Mingora)
        try:
            page.goto("https://olx.com.pk", timeout=35000)
            page.wait_for_timeout(5000)
            items = page.locator("li[aria-label='Listing']").all()
            for item in items[:20]:
                text = " ".join(item.inner_text().split())
                a_tag = item.locator("a").first
                href = a_tag.get_attribute("href") if a_tag.count() > 0 else ""
                if href and len(text) > 15:
                    full_url = href if href.startswith("http") else f"https://olx.com.pk{href}"
                    if full_url not in seen:
                        seen.add(full_url)
                        listings.append({
                            "title": text[:220],
                            "source": "OLX Swat Cars",
                            "link": full_url,
                            "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
                        })
        except Exception as e:
            print(f"OLX Swat error: {e}")

        # 2. Search DuckDuckGo Lite (no JS blocking) for public Facebook Swat NCP group posts
        try:
            page.goto("https://duckduckgo.com", timeout=30000)
            page.fill("input[name='q']", "site:facebook.com NCP cars Swat Mingora")
            page.press("input[name='q']", "Enter")
            page.wait_for_timeout(4000)

            links = page.locator("a.result-link").all()
            snippets = page.locator("td.result-snippet").all()
            for i, link_el in enumerate(links[:15]):
                href = link_el.get_attribute("href") or ""
                title = " ".join(link_el.inner_text().split())
                desc = " ".join(snippets[i].inner_text().split()) if i < len(snippets) else ""
                if "facebook.com" in href and href not in seen:
                    seen.add(href)
                    listings.append({
                        "title": title,
                        "details": desc,
                        "source": "Facebook Swat NCP Post/Group",
                        "link": href,
                        "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
                    })
        except Exception as e:
            print(f"DDG Lite Facebook search error: {e}")

        browser.close()

    print(f"Total live Swat listings collected: {len(listings)}")
    if listings:
        with open("cars.json", "w", encoding="utf-8") as f:
            json.dump(listings, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    scrape_live_swat_cars()
