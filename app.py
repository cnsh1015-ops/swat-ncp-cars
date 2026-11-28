import random
import requests
import streamlit as st
from google import genai
from google.genai import types

# 1. Page Configuration
st.set_page_config(
    page_title="Swat NCP Car Finder AI",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom Styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #6c757d;
        font-size: 1rem;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Initialize Gemini Client
api_key = st.secrets["GEMINI_API_KEY"].strip()
client = genai.Client(api_key=api_key)

# ⚠️ REPLACE THESE TWO LINES WITH YOUR REAL RAW GITHUB URLs:
JSON_URL = "https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/cars.json"
TXT_URL = "https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/posts.txt"

# 4. Cached Data Loader
@st.cache_data(ttl=600, show_spinner="Loading latest Swat car listings...")
def load_all_inventory():
    combined_data = ""
    json_loaded = False
    txt_loaded = False

    try:
        r_json = requests.get(JSON_URL, timeout=10)
        if r_json.status_code == 200:
            combined_data += f"STRUCTURED LISTINGS:\n{r_json.text}\n\n"
            json_loaded = True
    except Exception:
        pass

    try:
        r_txt = requests.get(TXT_URL, timeout=10)
        if r_txt.status_code == 200:
            combined_data += f"BULK FACEBOOK POSTS:\n{r_txt.text}\n"
            txt_loaded = True
    except Exception:
        pass

    return combined_data, json_loaded, txt_loaded

inventory_data, json_ok, txt_ok = load_all_inventory()

# 5. Sidebar
with st.sidebar:
    st.header("🏔️ Swat NCP Car Finder")
    st.caption("AI-powered search across Mingora, Kabal, Matta, Khwazakhela, Bahrain & Charbagh.")

    if json_ok or txt_ok:
        st.success("● Live Inventory Connected")
    else:
        st.warning("● Check GitHub Raw URLs")

    if st.button("🔄 Refresh Listings", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("🛡️ Buyer Checklist")
    st.info(
        "• **Malakand Division:** Verify local NCP registration slip.\n"
        "• **Chassis Check:** Inspect original chassis plate before paying.\n"
        "• **Paint Terms:** *Genuine* = Original paint | *Shower* = Repainted."
    )

# 6. Main Header
st.markdown('<div class="main-header">🚗 Swat NCP Car Finder AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Search hundreds of Swat NCP cars or take a break with quick car games!</div>', unsafe_allow_html=True)

# 7. Navigation Tabs
tab_finder, tab_games = st.tabs(["🔍 Car Finder AI", "🎮 Swat Car Mini-Games"])

# ==========================================
# TAB 1: CAR FINDER AI
# ==========================================
with tab_finder:
    st.caption("⚡ Quick Searches:")
    col1, col2, col3, col4 = st.columns(4)
    quick_prompt = None

    with col1:
        if st.button("🚙 Vitz / Mira < 18 Lakh", use_container_width=True):
            quick_prompt = "Show me Vitz or Mira under 18 lakh in Swat"
    with col2:
        if st.button("🚘 Fielder / Corolla", use_container_width=True):
            quick_prompt = "List available Toyota Fielder or Corolla cars with price and location"
    with col3:
        if st.button("🏔️ 4x4 / Surf / Prado", use_container_width=True):
            quick_prompt = "Show me 4x4 SUVs like Surf, Prado, or Pajero in Mingora or Swat"
    with col4:
        if st.button("✨ Genuine / Original", use_container_width=True):
            quick_prompt = "Show me non-accidental genuine original paint cars available right now"

    st.divider()

    system_instruction = f"""
    You are an expert assistant for Non-Custom Paid (NCP) cars in Swat (Mingora, Kabal, Matta, Khwazakhela, Bahrain, Charbagh).
    Search through ALL the listings and bulk Facebook posts below to find cars matching the user's request.
    Understand English, Roman Urdu, and Pashto ('demand' = asking price, 'lakh' = 100,000 PKR, 'shower' = repainted, 'genuine' = original paint).

    Format each matching car cleanly as a bullet block with bold labels:
    - **Car Model & Year:**
    - **Demand / Price:**
    - **Swat Location:**
    - **Details & Contact:** (Include seller number/link if available)

    If no exact match is found, suggest the closest alternatives in the database.
    End your response with a brief reminder to verify Malakand Division registration and chassis numbers before purchasing.

    INVENTORY DATABASE:
    {inventory_data}
    """

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Assalam-o-Alaikum! Tell me which car, model, or budget you are looking for in Swat (e.g., *'Aqua under 22 lakh in Mingora'* or *'4x4 Surf'*)."
            }
        ]

    for msg in st.session_state.messages:
        avatar = "🚗" if msg["role"] == "assistant" else "🧑"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    user_input = st.chat_input("Search Swat NCP cars (e.g., Vitz or Mira under 18 lakh in Mingora)...")
    prompt = quick_prompt if quick_prompt else user_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🚗"):
            with st.spinner("Searching Swat car listings..."):
                reply_text = None
                last_error = ""

                preferred_models = ["gemini-2.5-flash", "gemini-2.0-flash"]
                try:
                    for m in client.models.list():
                        if "gemini" in m.name.lower() and "embedding" not in m.name.lower() and "image" not in m.name.lower():
                            if m.name not in preferred_models:
                                preferred_models.append(m.name)
                except Exception as e:
                    last_error = f"ListModels error: {e}"

                for model_name in preferred_models:
                    try:
                        response = client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                temperature=0.3,
                            )
                        )
                        reply_text = response.text
                        break
                    except Exception as e:
                        last_error = f"{model_name}: {e}"

                if not reply_text:
                    reply_text = f"⚠️ Could not fetch results right now. Error: `{last_error}`"

                st.markdown(reply_text)
                st.session_state.messages.append({"role": "assistant", "content": reply_text})

# ==========================================
# TAB 2: SMALL CAR MINI-GAMES
# ==========================================
with tab_games:
    game_col1, game_col2 = st.columns(2)

    # --- GAME 1: GUESS THE SWAT NCP MARKET PRICE ---
    with game_col1:
        st.subheader("💰 Game 1: Guess the Swat NCP Demand")
        st.write("Test your Swat market knowledge! Guess the market price (in Lakhs) of the car below.")

        car_challenges = [
            {"car": "Toyota Vitz 2015 (Genuine, Mingora)", "price": 17},
            {"car": "Daihatsu Mira 2018 (Bumper-to-Bumper, Kabal)", "price": 15},
            {"car": "Toyota Fielder Hybrid 2014 (Clean, Matta)", "price": 23},
            {"car": "Toyota Hilux Surf 2004 4x4 (Bahrain)", "price": 34},
            {"car": "Toyota Aqua 2016 (Push Start, Khwazakhela)", "price": 21},
            {"car": "Honda Vezel 2015 Z-Package (Mingora)", "price": 29},
        ]

        if "current_car" not in st.session_state:
            st.session_state.current_car = random.choice(car_challenges)
            st.session_state.price_score = 0

        st.info(f"🚘 **Car:** {st.session_state.current_car['car']}")
        guess = st.slider("Your Price Guess (in Lakhs PKR):", min_value=10, max_value=45, value=20)

        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("✅ Check Price", use_container_width=True):
                actual = st.session_state.current_car["price"]
                diff = abs(guess - actual)
                if diff == 0:
                    st.balloons()
                    st.session_state.price_score += 10
                    st.success(f"🎯 Spot on! Exact demand is **{actual} Lakh**! (+10 pts)")
                elif diff <= 2:
                    st.session_state.price_score += 5
                    st.success(f"👏 Very close! Market demand is **{actual} Lakh**. (+5 pts)")
                else:
                    st.error(f"❌ Off by {diff} Lakh! Market demand is around **{actual} Lakh**.")
        with btn_c2:
            if st.button("⏭️ Next Car", use_container_width=True):
                st.session_state.current_car = random.choice(car_challenges)
                st.rerun()

        st.caption(f"🏆 Your Dealer Score: **{st.session_state.price_score} points**")

    # --- GAME 2: MINGORA TO KALAM 4x4 HILL CLIMB ---
    with game_col2:
        st.subheader("🏔️ Game 2: Mingora to Kalam 4x4 Race")
        st.write("Drive your 4x4 Surf from **Mingora (0 km)** to **Kalam (100 km)** in as few turns as possible!")

        if "km_driven" not in st.session_state:
            st.session_state.km_driven = 0
            st.session_state.turns = 0
            st.session_state.race_log = "Engine started in Mingora! Press Drive to begin."

        st.progress(min(st.session_state.km_driven / 100, 1.0))
        st.write(f"📍 **Distance Covered:** {st.session_state.km_driven} / 100 km | ⏱️ **Turns:** {st.session_state.turns}")
        st.warning(st.session_state.race_log)

        r_c1, r_c2 = st.columns(2)
        with r_c1:
            if st.button("⛽ Accelerate 4x4", use_container_width=True, disabled=(st.session_state.km_driven >= 100)):
                st.session_state.turns += 1
                msg, distance = random.choice([
                    ("Clear road past Khwazakhela! +25 km", 25),
                    ("Smooth cruise through Bahrain! +20 km", 20),
                    ("Heavy traffic near Fizagat! +10 km", 10),
                    ("Steep rocky climb, 4L gear engaged! +15 km", 15),
                    ("Landslide delay! +5 km", 5),
                ])
                st.session_state.km_driven = min(100, st.session_state.km_driven + distance)
                st.session_state.race_log = msg
                if st.session_state.km_driven >= 100:
                    st.balloons()
                    st.session_state.race_log = f"🏁 Reached Kalam in {st.session_state.turns} turns!"
                st.rerun()

        with r_c2:
            if st.button("🔄 Restart Race", use_container_width=True):
                st.session_state.km_driven = 0
                st.session_state.turns = 0
                st.session_state.race_log = "Back at Mingora starting line!"
                st.rerun()
