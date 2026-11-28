import json
import requests
import streamlit as st
from google import genai

st.set_page_config(page_title="Swat NCP Car Finder", page_icon="🚗")
st.title("🚗 Swat NCP Car Finder AI")

api_key = st.secrets["GEMINI_API_KEY"].strip()
client = genai.Client(api_key=api_key)

JSON_URL = "https://githubusercontent.com"
TXT_URL = "https://githubusercontent.com"

def load_all_inventory():
    combined_data = ""
    try:
        r_json = requests.get(JSON_URL, timeout=10)
        if r_json.status_code == 200:
            combined_data += f"STRUCTURED LISTINGS:\n{r_json.text}\n\n"
    except Exception:
        pass

    try:
        r_txt = requests.get(TXT_URL, timeout=10)
        if r_txt.status_code == 200:
            combined_data += f"BULK FACEBOOK POSTS:\n{r_txt.text}\n"
    except Exception:
        pass

    return combined_data

inventory_data = load_all_inventory()

system_instruction = f"""
You are an expert assistant for Non-Custom Paid (NCP) cars in Swat (Mingora, Kabal, Matta, Khwazakhela, Bahrain, Charbagh).
Search through ALL the listings and bulk Facebook posts below to find cars matching the user's request.
Understand English, Roman Urdu, and Pashto ('demand' = asking price, 'lakh' = 100,000 PKR, 'shower' = repainted, 'genuine' = original paint).
For each matching car, clearly list:
- Car Model & Year
- Demand / Price
- Swat Location
- Seller Contact / Key Details & Link (if provided)

Remind buyers to verify Malakand Division registration and chassis numbers before purchasing.

INVENTORY DATABASE:
{inventory_data}
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input("Search hundreds of Swat NCP cars (e.g., Vitz or Mira under 18 lakh in Mingora)"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    reply_text = None
    last_error = ""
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
        reply_text = f"⚠️ Error: `{last_error}`"

    st.session_state.messages.append({"role": "assistant", "content": reply_text})
    st.chat_message("assistant").write(reply_text)
