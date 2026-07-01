import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import time

from main import Simulation

st.set_page_config(
    page_title="ReinforCents Lite",
    layout="wide"
)

st.title("📈 ReinforCents Lite")

# ------------------------
# Session State
# ------------------------
if "sim" not in st.session_state:
    st.session_state.sim = Simulation()

if "running" not in st.session_state:
    st.session_state.running = False

sim = st.session_state.sim

# --- RECALIBRATED SANITY SLIDERS ---
steps_per_frame = st.sidebar.slider(
    "Market Days Per Tick",
    min_value=1,
    max_value=10,
    value=1,
    help="How many market days execute before redrawing the dashboard."
)

refresh_delay = st.sidebar.slider(
    "Frame Delay (Seconds)",
    min_value=0.2,
    max_value=1.0,
    value=0.50,
    step=0.01,
    help="Lower values mean faster processing. Higher values slow down execution for easier reading."
)

# ------------------------
# Controls
# ------------------------
c1, c2, c3 = st.columns(3)

if c1.button("▶ Start"):
    st.session_state.running = True

if c2.button("⏸ Pause"):
    st.session_state.running = False

if c3.button("🔄 Reset"):
    st.session_state.sim = Simulation()
    st.session_state.running = False
    st.rerun()

# ------------------------
# Placeholders (Fixes the Flickering)
# ------------------------
metrics_container = st.empty()

left, right = st.columns([3, 1])
with left:
    chart_container = st.empty()

with right:
    st.subheader("Leaderboard")
    leaderboard_container = st.empty()
    
    st.subheader("RL Trader")
    rl_metrics_container = st.empty()

# ------------------------
# UI Rendering Function
# ------------------------
def render_ui():
    """Renders the entire dashboard using the persistent containers."""
    # 1. Main Metrics
    rl_wealth = sim.rl_trader.cash + sim.rl_trader.shares * sim.market_price
    with metrics_container.container():
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Day", sim.day)
        m2.metric("Price", round(sim.market_price, 2))
        m3.metric("Trades", sim.totaltrades)
        m4.metric("RL Wealth", round(rl_wealth, 2))

    # 2. Plotly Chart
    prices = sim.price_history
    price_min = min(prices)
    price_max = max(prices)
    padding = max(3, (price_max - price_min) * 0.15)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(range(len(prices))), y=prices, mode="lines", name="Market Price"))
    fig.add_hline(y=sim.INITIAL_PRICE, line_dash="dash", annotation_text="Initial Price")
    fig.add_scatter(x=[len(prices) - 1], y=[prices[-1]], mode="markers", name="Current Price", marker=dict(size=12))
    fig.update_yaxes(range=[price_min - padding, price_max + padding])
    fig.update_layout(title="Market Price", height=550, margin=dict(l=20, r=20, t=50, b=20))
    chart_container.plotly_chart(fig, use_container_width=True, key=f"chart_day_{sim.day}")

    # 3. Leaderboard DataFrame
    leaderboard = []
    for trader in sim.traders.values():
        wealth = trader.cash + trader.shares * sim.market_price
        profit = wealth - (sim.INITIAL_CASH + sim.INITIAL_SHARES * sim.INITIAL_PRICE)
        leaderboard.append((trader.trader_id, round(profit, 2)))
    
    leaderboard.sort(key=lambda x: x[1], reverse=True)
    leaderboard_df = pd.DataFrame(leaderboard, columns=["Trader", "Profit"])
    leaderboard_container.dataframe(leaderboard_df, use_container_width=True, hide_index=True)

    # 4. RL Trader Metrics
    with rl_metrics_container.container():
        st.metric("Cash", round(sim.rl_trader.cash, 2))
        st.metric("Shares", sim.rl_trader.shares)
        st.metric("Net Worth", round(rl_wealth, 2))

# Render static state first
render_ui()

# ------------------------
# Engine In-Place Loop
# ------------------------
if st.session_state.running and not sim.is_finished():
    while st.session_state.running and not sim.is_finished():
        # Advance simulation by user-defined step bunching
        for _ in range(steps_per_frame):
            if sim.is_finished():
                break
            sim.step()
        
        # Redraw components directly into their static slots
        render_ui()
        
        # Exact timeline delay mapping
        time.sleep(refresh_delay)
        
    if sim.is_finished():
        st.session_state.running = False
        st.rerun()