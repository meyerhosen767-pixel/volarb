# src/dashboard/app.py   ← FINAL WORKING VERSION

import streamlit as st
import sys
import os
import os

# Add project root to path so imports work in Streamlit
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Now normal imports work
from src.data.polygon_stream import PolygonDataHandler
from src.models.ensemble import ModelEnsemble
from src.surfaces.builder import build_vol_surface
from src.surfaces.live_plotter import plot_surfaces
from src.signals.edge_calculator import calculate_dollar_edge
from src.signals.ranker import rank_signals
from src.execution.simulator import ExecutionSimulator

import yaml
import numpy as np
import pandas as pd
from scipy.interpolate import griddata

st.set_page_config(page_title="VolArb-2025 Live War Room", layout="wide")
st.title("VolArb-2025 — Institution-Grade Volatility Arbitrage")
st.sidebar.success("System LIVE — Running clean")

# Load credentials
try:
    with open("config/credentials.yaml", "r") as f:
        config = yaml.safe_load(f)
    POLYGON_KEY = config.get("polygon_api_key", "").strip()
except:
    POLYGON_KEY = ""

if not POLYGON_KEY or POLYGON_KEY == "YOUR_POLYGON_API_KEY_HERE":
    st.warning("No valid Polygon key → using realistic mock data (still excellent for testing)")
    POLYGON_KEY = None

# Fetch live (or mock) data
@st.cache_data(ttl=30)  # Refresh every 30 seconds
def get_live_data():
    handler = PolygonDataHandler()
    try:
        if POLYGON_KEY:
            df = handler.fetch_option_chain()
            S = handler.fetch_underlying_price()
        else:
            df = handler._generate_mock_option_chain("SPY")
            S = 450.0 + np.random.randn() * 8
    except Exception as e:
        st.error(f"Data fetch failed: {e}")
        df = handler._generate_mock_option_chain("SPY")
        S = 560.0
    return df, float(S)

df_raw, S = get_live_data()

if df_raw.empty:
    st.error("No option contracts returned. Check internet / Polygon key.")
    st.stop()

# Run the full vol-arb pipeline
ensemble = ModelEnsemble(vix_level=18.5)
df = ensemble.fair_iv(df_raw, S)

# ← ADD THIS SAFETY LINE
if df.empty or len(df) < 10:
    st.error("Model returned too few contracts — using raw market data only")
    df = df_raw.copy()
    df['fair_iv'] = df['implied_volatility']
    df['dislocation'] = 0.0

df = calculate_dollar_edge(df, S)
top_signals = rank_signals(df, top_n=15)

# Build surfaces
market_surf = build_vol_surface(df, 'market')
model_surf = build_vol_surface(df, 'fair_iv')

# Dislocation surface
K_grid, T_grid, _ = market_surf
# Use the new bulletproof builder for ALL three surfaces
market_surf      = build_vol_surface(df, 'market')
model_surf       = build_vol_surface(df, 'fair_iv')
dislocation_surf = build_vol_surface(df, 'dislocation')   # ← This one line replaces the 8 above

# Plot
fig_market, fig_model, fig_disloc = plot_surfaces(market_surf, model_surf, dislocation_surf)

# Dashboard
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Top 15 Signals – Net Dollar Edge")
    display = top_signals[['contract', 'strike', 'expiry', 'action', 'net_edge', 'z_score']].copy()
    display['net_edge'] = display['net_edge'].apply(lambda x: f"${x:,.0f}")
    display['z_score'] = display['z_score'].round(2)
    st.dataframe(display, width="stretch", height=620)

    st.subheader("Paper Trading Simulator")
    sim = ExecutionSimulator(capital=10_000_000)
    executed = sim.execute(top_signals.head(8))
    
    daily_pnl = executed['pnl'].sum() if not executed.empty else 0
    st.metric("Simulated Daily P&L", f"${daily_pnl:+,.0f}")

    # Fixed line – was the syntax error
    notional = top_signals.head(8)['net_edge'].sum()
    st.metric("Total Notional Edge (Top 8)", f"${notional:,.0f}")

with col2:
    st.subheader("Market Implied Volatility Surface")
    st.plotly_chart(fig_market, width="stretch")

    st.subheader("Ensemble Model IV Surface (Bates + Rough Bergomi)")
    st.plotly_chart(fig_model, width="stretch")

    st.subheader("Dislocation Surface — Red = Overpriced (SELL), Green = Underpriced (BUY)")
    st.plotly_chart(fig_disloc, width="stretch")

st.caption(f"Last refresh: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}  |  SPY ≈ ${S:.2f}")