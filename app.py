import json
import streamlit as st
from google import genai

st.set_page_config(page_title="Swat NCP Car Finder", page_icon="🚗")
st.title("🚗 Swat NCP Car Finder AI")

# Reads your secret API key safely from Streamlit Cloud settings
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

with open("cars.json", "r", encoding="utf-8") as f:
    car_listings = json.load(f)

system_instruction = f"""
You are an expert assistant for Non-Custom Paid (NCP) cars in Swat (Mingora, Kabal, Matta, Khwazakhela, Bahrain).
Answer questions ONLY using the car listings provided below.
Understand English, Roman Urdu, and Pashto ('demand' = asking price, 'lakh' = 100,000 PKR, 'shower' = repainted).
List the Car Model, Demand/Price, Swat Location, and Details for each match.
Remind buyers to verify Malakand Division registration and chassis numbers before purchasing.

CAR LISTINGS:
{json.dumps(car_listings, ensure_ascii=False)}
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input("Ask e.g., Show me NCP cars under 16 lakh in Mingora"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=f"{system_instruction}\n\nUser Question: {prompt}"
    )

    st.session_state.messages.append({"role": "assistant", "content": response.text})
    st.chat_message("assistant").write(response.text)
