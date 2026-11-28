import os
import json
import requests
from google import genai
from google.genai import types

# 1. Add the website URLs you want to auto-fetch cars from
TARGET_URLS = [
    "https://northwheels.pk",
    # You can add more public car listing URLs below:
    # "https://example.com",
]

api_key = os.environ["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

raw_pages_text = ""

# 2. Fetch clean text from each website using Jina Reader
for url in TARGET_URLS:
    try:
        reader_url = f"https://jina.ai{url}"
        response = requests.get(reader_url, timeout=30)
        if response.status_code == 200:
            raw_pages_text += f"\n--- SOURCE: {url} ---\n{response.text[:25000]}\n"
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")

# 3. Ask Gemini to extract all cars into your exact JSON format
if raw_pages_text.strip():
    prompt = f"""
    Extract all Swat / Malakand NCP car listings from the webpage text below.
    Return ONLY a valid JSON array matching this exact schema:
    [
      {{
        "car": "Car Make, Model & Year",
        "demand": "Price in lakh or Contact seller",
        "location": "Area in Swat (e.g., Mingora, Matta, Khwazakhela)",
        "details": "Mileage, transmission, fuel, paint condition, seller contact if listed",
        "link": "Direct link to the car or source website"
      }}
    ]

    WEBPAGE TEXT:
    {raw_pages_text}
    """

    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        )
    )

    # 4. Validate and save to cars.json
    cars_list = json.loads(res.text)
    if isinstance(cars_list, list) and len(cars_list) > 0:
        with open("cars.json", "w", encoding="utf-8") as f:
            json.dump(cars_list, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved {len(cars_list)} cars to cars.json!")
else:
    print("⚠️ No webpage text fetched.")
