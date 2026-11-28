import json
import os
import requests
from google import genai

# 1. Put your car website links here (Jina handles them automatically):
WEBSITES = [
    "https://northwheels.pk",
]

api_key = os.environ.get("GEMINI_API_KEY", "").strip()
client = genai.Client(api_key=api_key)

all_page_text = ""

# 2. Jina Reader automatically fetches each website cleanly
for url in WEBSITES:
    try:
        jina_link = f"https://jina.ai{url}"
        response = requests.get(jina_link, timeout=30)
        if response.status_code == 200 and len(response.text) > 200:
            all_page_text += f"\n--- SOURCE: {url} ---\n{response.text[:25000]}\n"
    except Exception as e:
        print(f"Skipped {url}: {e}")

# 3. Gemini turns the text into your exact cars.json format
if all_page_text:
    prompt = f"""
    Extract all Swat / Malakand NCP cars from the text below into a valid JSON array.
    Use ONLY this exact structure:
    [
      {{
        "car": "Car Model & Year",
        "demand": "Price in lakh or Contact seller",
        "location": "Swat area (e.g., Mingora, Kabal, Matta)",
        "details": "Mileage, fuel, condition, seller phone if listed",
        "link": "Source URL"
      }}
    ]
    Return ONLY raw JSON without ```json markdown tags.

    TEXT:
    {all_page_text}
    """

    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    clean_json = res.text.strip().removeprefix("```json").removesuffix("```").strip()
    parsed_cars = json.loads(clean_json)

    # 4. Safety check: only overwrite cars.json if new cars were actually found
    if isinstance(parsed_cars, list) and len(parsed_cars) > 0:
        with open("cars.json", "w", encoding="utf-8") as f:
            json.dump(parsed_cars, f, indent=2, ensure_ascii=False)
        print(f"Success! Updated {len(parsed_cars)} cars.")
