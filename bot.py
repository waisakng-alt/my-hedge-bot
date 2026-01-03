import streamlit as st
import ccxt
import pandas as pd
from datetime import datetime

# 1. Page Style & Theme
st.set_page_config(page_title="Hedge Pro Master v3.0", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0d1117; color: white; }
    .pnl-box { padding: 20px; border-radius: 10px; text-align: center; border: 1px solid #30363d; background-color: #161b22; }
    .profit-glow { box-shadow: 0 0 25px #00ff88; border: 2px solid #00ff88 !important; background-color: #062016 !important; }
    .clock-style { font-size: 32px; font-family: 'Courier New'; color: #00ff88; text-align: right; font-weight: bold; text-shadow: 0 0 10px #00ff88; }
    </style>
    """, unsafe_allow_html=True)

# 2. Coin Fetching Logic (With Update Feature)
@st.cache_data(ttl=86400) # 24 ghante tak list save rakhega
def fetch_all_futures_coins():
    try:
        # Binance se live coins uthana
        exchange = ccxt.binance({'options': {'defaultType': 'future'}})
        markets = exchange.load_markets()
        # Sirf USDT pairs aur jo 'active' hain
        symbols = [s for s, m in markets.items() if '/USDT' in s and m['active']]
        return sorted(symbols)
    except Exception as e:
        return ["BTC/USDT", "ETH/USDT", "SOL/USDT"]

# 3. Header & Live 12-Hour Clock
col_title, col_clock = st.columns([3, 1])
with col_title:
    st.title("🏹 Hedge Pro: Master Terminal")
with col_clock:
    now = datetime.now().strftime("%I:%M:%S %p") 
    st.markdown(f'<p class="clock-style">🕒 {now}</p>', unsafe_allow_html=True)

# 4. Sidebar: API Keys & Coin Updater
with st.sidebar:
    st.title("🛡️ CONTROL CENTER")
    
    # --- COIN UPDATER BUTTON ---
    st.subheader("🔄 Market Update")
    if st.button("♻️ Update All Coins List"):
        st.cache_data.clear() # Cache saaf karega taake naye coins load hon
        st.success("Updating Market Data...")
        st.rerun()

    st.divider()
    ex_list = ["Binance", "Bybit", "OKX", "Kucoin"]
    mode_tab = st.radio("Global Mode", ["💰 REAL", "🧪 DEMO"], horizontal=True)
    
    for ex in ex_list:
        with st.expander(f"{ex} ({mode_tab})"):
            st.text_input(f"Key", type="password", key=f"{ex}_{mode_tab}_k")
            st.text_input(f"Secret", type="password", key=f"{ex}_{mode_tab}_s")
            if ex == "OKX":
                st.text_input("Passphrase", type="password", key=f"okx_{mode_tab}_p")

# 5. Load Coins
all_coins = fetch_all_futures_coins()

# 6. Main UI Tabs
tab1, tab2 = st.tabs(["💰 REAL TRADING", "🧪 DEMO PRACTICE"])

def render_monitor(mode_name, is_demo):
    st.subheader(f"Mode: {mode_name}")
    
    # Coin Selection (Naye purane sab coins yahan honge)
    col_coin, col_info = st.columns([2, 1])
    with col_coin:
        selected_pair = st.selectbox(f"🎯 Select Coin ({len(all_coins)} available)", all_coins, key=f"sel_{mode_name}")
    with col_info:
        st.info(f"Scanning {selected_pair}")

    # 4-Exchange Scanner
    if st.button(f"🔍 SCAN ALL EXCHANGES", key=f"scan_{mode_name}"):
        st.write("### Live Spreads")
        # Placeholder data
        df = pd.DataFrame([
            {"Exchange": "Binance", "Price": "$--", "Funding": "0.01%", "Status": "Ready"},
            {"Exchange": "Bybit", "Price": "$--", "Funding": "0.012%", "Status": "Ready"},
            {"Exchange": "OKX", "Price": "$--", "Funding": "0.009%", "Status": "Ready"},
            {"Exchange": "Kucoin", "Price": "$--", "Funding": "0.011%", "Status": "Ready"},
        ])
        st.table(df)

    st.divider()
    
    # PNL Tracker Area
    c1, c2, c3 = st.columns(3)
    c1.metric("Long Side", "+$0.00")
    c2.metric("Short Side", "-$0.00")
    with c3:
        st.markdown(f"""
            <div class="pnl-box">
                <p>TOTAL NET PNL</p>
                <h1 style="color:#00ff88;">$0.00</h1>
            </div>
        """, unsafe_allow_html=True)

    st.divider()
    # Execution
    col_x, col_y = st.columns(2)
    with col_x:
        st.selectbox("Long Exch.", ex_list, key=f"l_{mode_name}")
        if st.button(f"🚀 OPEN HEDGE", key=f"op_{mode_name}"):
            st.warning("Sending Dual Orders...")
    with col_y:
        st.selectbox("Short Exch.", ex_list, index=1, key=f"s_{mode_name}")
        if st.button(f"🛑 CLOSE HEDGE", key=f"cl_{mode_name}"):
            st.error("Closing Positions...")

with tab1: render_monitor("Real", False)
with tab2: render_monitor("Demo", True)
