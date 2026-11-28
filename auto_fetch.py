import json
import os
import requests
from google import genai

# 1. Add ANY public car listing URLs you want to auto-fetch here:
WEBSITES = [
    "https://northwheels.pk",
    # Add more links below (keep quotes and commas), e.g.:
    # "https://olx.com.pk",
]

api_key = os.environ.get("GEMINI_API_KEY", "").strip()
client = genai.Client(api_key=api_key)

all_page_text = ""

# 2. Jina Reader automatically converts any website into clean readable text
for url in WEBSITES:
    try:
        reader_url = f"https://jina.ai{url}"
        response = requests.get(reader_url, timeout=30)
        if response.status_code == 200:
            all_page_text += f"\n--- SOURCE: {url} ---\n{response.text[:25000]}\n"
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")

# 3. Ask Gemini to extract all cars into your exact cars.json format
if all_page_text:
    prompt = f"""
    Extract all Swat / Malakand NCP cars from the website text below into a valid JSON array.
    Use ONLY this exact structure for each car:
    [
      {{
        "car": "Car Model & Year",
        "demand": "Price in lakh or Contact seller",
        "location": "Swat area (e.g., Mingora, Kabal, Matta)",
        "details": "Mileage, fuel, paint condition, seller phone if listed",
        "link": "Source URL"
      }}
    ]
    Return ONLY raw JSON (no markdown ```json tags).

    WEBSITE TEXT:
    {all_page_text}
    """

    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    clean_json = res.text.strip().removeprefix("```json").removesuffix("```").strip()

    # Validate and save to cars.json
    parsed_cars = json.loads(clean_json)
    with open("cars.json", "w", encoding="utf-8") as f:
        json.dump(parsed_cars, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(parsed_cars)} cars to cars.json!")
