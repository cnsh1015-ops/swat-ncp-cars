import json
import requests
import streamlit as st
from google import genai

st.set_page_config(page_title="Swat NCP Car Finder", page_icon="🚗")
st.title("🚗 Swat NCP Car Finder AI")

api_key = st.secrets["GEMINI_API_KEY"].strip()
client = genai.Client(api_key=api_key)

RAW_JSON_URL = "https://githubusercontent.com"

def load_cars():
    try:
        res = requests.get(RAW_JSON_URL, timeout=10)
        return res.json()
    except Exception:
        with open("cars.json", "r", encoding="utf-8") as f:
            return json.load(f)

car_listings = load_cars()

system_instruction = f"""
You are an expert assistant for Non-Custom Paid (NCP) cars in Swat (Mingora, Kabal, Matta, Khwazakhela, Bahrain).
Answer questions ONLY using the car listings provided below.
Understand English, Roman Urdu, and Pashto ('demand' = asking price, 'lakh' = 100,000 PKR, 'shower' = repainted).
For each matching car, show the Title/Model, Post Details/Price, Swat Location, and clickable Link.
Remind buyers to verify Malakand Division registration and chassis numbers before purchasing.

CAR LISTINGS:
{json.dumps(car_listings, ensure_ascii=False)}
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input("Ask e.g., Show me NCP cars in Mingora with Facebook links"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    reply_text = None
    last_error = ""

    # Automatically asks Google which Gemini models are active on your API key
    available_models = []
    try:
        for m in client.models.list():
            if "gemini" in m.name.lower() and "embedding" not in m.name.lower() and "image" not in m.name.lower():
                available_models.append(m.name)
    except Exception as e:
        last_error = f"ListModels error: {e}"

    for model_name in available_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=f"{system_instruction}\n\nUser Question: {prompt}"
            )
            reply_text = response.text
            break
        except Exception as e:
            last_error = f"{model_name}: {e}"

    if not reply_text:
        reply_text = f"⚠️ Models found: `{available_models}` | Error: `{last_error}`"

    st.session_state.messages.append({"role": "assistant", "content": reply_text})
    st.chat_message("assistant").write(reply_text)
