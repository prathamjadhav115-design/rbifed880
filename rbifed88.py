import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- 1. CONFIGURATION: INITIAL VALUES & CONCEPTUAL SENSITIVITIES ---
# These are conceptual values to show the COMPARATIVE EFFECT, not historical data.

# Initial Market Conditions
INITIAL_INR_USD = 83.00
INITIAL_IN_10Y = 7.30  # India 10-Year G-Sec Yield (%)
INITIAL_US_10Y = 4.50  # US 10-Year Treasury Yield (%)
INITIAL_IN_CPI = 5.5   # India CPI (%)
INITIAL_US_PCE = 3.5   # US Core PCE (%)
INITIAL_US_UNEMP = 3.8 # US Unemployment Rate (%)

# Conceptual Sensitivity Coefficients (based on 100bps policy change)
# Sensitivity to Fed (Spillover Effect)
FED_INR_SENSITIVITY = 0.005 # 100bps Fed hike moves INR/USD by 0.5% (depreciation)
FED_FPI_SENSITIVITY = -500  # 100bps Fed hike causes -$500M FPI outflow
FED_GSEC_SENSITIVITY = 0.8  # 100bps Fed hike moves US 10-Yr by 80bps

# Sensitivity to RBI (Domestic Effect)
RBI_INR_SENSITIVITY = 0.001 # 100bps RBI hike moves INR/USD by -0.1% (appreciation)
RBI_GSEC_SENSITIVITY = 0.5
RBI_CPI_SENSITIVITY = -0.1  # 100bps RBI hike lowers CPI by 0.1%

# --- 2. STREAMLIT APP LAYOUT AND INPUTS ---

st.set_page_config(layout="wide")

st.title("🏦 RBI vs. Fed Comprehensive Policy Simulator")
st.markdown("Use the controls below to simulate policy changes and external shocks to visualize the distinct transmission channels, mandates, and global spillover effects.")

# --- Policy Action Sliders (Rates & Tools) ---
st.header("1. Central Bank Policy Actions (Core Tools)")
col_fed, col_rbi = st.columns(2)

with col_fed:
    st.subheader("🇺🇸 Federal Reserve (Fed Funds Rate & Balance Sheet)")
    fed_change_bps = st.slider("Simulate Fed Rate Change (bps)", -100, 100, 0, 25)
    fed_balance_change = st.slider("Simulate Balance Sheet (QE/QT in $B)", -500, 500, 0, 50, help="Negative is QT (Tightening); Positive is QE (Easing).")

with col_rbi:
    st.subheader("🇮🇳 Reserve Bank of India (Repo Rate & Liquidity Tools)")
    rbi_change_bps = st.slider("Simulate RBI Repo Rate Change (bps)", -100, 100, 0, 25)
    rbi_crr_change = st.slider("Simulate CRR/SLR Change (bps)", -100, 100, 0, 25, help="Increase in CRR/SLR tightens systemic liquidity (RBI's direct tool).")

# --- Economic Shocks & Transmission ---
st.header("2. External Shocks and Transmission Factors")
col_shock, col_lag = st.columns(2)

with col_shock:
    st.subheader("US Employment Shock (Fed Mandate Driver)")
    unemp_shock = st.slider("Simulate US Unemployment Shock (%)", -0.5, 1.0, 0.0, 0.1, help="Higher shock increases pressure on the Fed to prioritize employment.")

with col_lag:
    st.subheader("Credit Transmission Lag (Policy Effectiveness)")
    # Simulates the portion of the rate cut that is passed on to consumers/businesses
    in_trans_lag = st.slider("RBI Policy Pass-through to Lending Rate (%)", 0, 100, 50, 10, help="Lower % indicates slower and less complete policy transmission in India.")
    us_trans_lag = 95 # Fed transmission is assumed to be fast and high conceptually

st.markdown("---")

# --- 3. CALCULATION OF SIMULATED OUTCOMES ---

fed_change_percent = fed_change_bps / 100
rbi_change_percent = rbi_change_bps / 100

# 3.1 INR/USD & Capital Flows (Spillover Effect & Cash Flow Movement)
inr_usd_fed_effect = fed_change_percent * FED_INR_SENSITIVITY * INITIAL_INR_USD * 100
inr_usd_rbi_effect = -rbi_change_percent * RBI_INR_SENSITIVITY * INITIAL_INR_USD * 100 
net_inr_usd_change = inr_usd_fed_effect + inr_usd_rbi_effect
final_inr_usd = INITIAL_INR_USD + net_inr_usd_change
final_fpi_flow = (fed_change_percent * FED_FPI_SENSITIVITY) 

# 3.2 Yield Curve (10-Year Rate)
final_us_10y = INITIAL_US_10Y + (fed_change_percent * FED_GSEC_SENSITIVITY)
final_in_10y = INITIAL_IN_10Y + (rbi_change_percent * RBI_GSEC_SENSITIVITY)

# 3.3 Inflation & Employment (Mandates)
final_in_cpi = INITIAL_IN_CPI + (rbi_change_percent * RBI_CPI_SENSITIVITY)
final_us_unemp = INITIAL_US_UNEMP + unemp_shock

# 3.4 Credit Transmission Lag (The actual change passed to the public)
in_lending_rate_change = rbi_change_bps * (in_trans_lag / 100)
us_lending_rate_change = fed_change_bps * (us_trans_lag / 100)

# 3.5 Liquidity (Balance Sheet & CRR/SLR)
final_fed_bs = fed_balance_change 
final_rbi_liquidity = rbi_crr_change 

# --- 4. VISUALIZATION AND RESULTS ---

st.header("📈 Simulated Market Outcomes (Live Indicators)")

# --- Row 1: Key Financial Outcomes (INR/USD, FPI, Yields) ---
st.subheader("Financial and Currency Market Impact")
col_rate, col_flow, col_yield = st.columns(3)

with col_rate:
    st.metric(
        label=f"Final INR/USD Rate (Initial ₹{INITIAL_INR_USD:.2f})",
        value=f"₹{final_inr_usd:.2f}",
        delta=f"₹{net_inr_usd_change:.2f}"
    )
    # Line chart for exchange rate path
    plot_df = pd.DataFrame({
        'Time': ['Initial', 'Net Result'],
        'INR/USD Rate': [INITIAL_INR_USD, final_inr_usd]
    })
    fig_inr = px.line(plot_df, x='Time', y='INR/USD Rate', title="INR/USD Exchange Rate Simulation", markers=True)
    st.plotly_chart(fig_inr, use_container_width=True)


with col_flow:
    st.metric(
        label="Net FPI Flow (Simulated Cashflow Movement)",
        value=f"${final_fpi_flow:.0f} Million",
        delta="Outflow" if final_fpi_flow < 0 else "Inflow"
    )
    # Gauge for FPI flow
    fig_fpi = go.Figure(go.Indicator(
        mode="gauge+number",
        value=final_fpi_flow,
        title={'text': "Net FPI Change"},
        gauge={'axis': {'range': [-1000, 1000]},
               'bar': {'color': "darkblue"},
               'steps': [
                   {'range': [-1000, -250], 'color': "red"},
                   {'range': [250, 1000], 'color': "green"}],
               'threshold': {'line': {'color': "black", 'width': 4}, 'thickness': 0.75, 'value': 0}}
    ))
    fig_fpi.update_layout(height=300)
    st.plotly_chart(fig_fpi, use_container_width=True)

with col_yield:
    st.metric("US 10Y Yield", f"{final_us_10y:.2f}%")
    st.metric("India 10Y Yield", f"{final_in_10y:.2f}%")
    # Bar Chart for Yield Comparison
    yield_data = pd.DataFrame({
        'Country': ['US Treasury', 'India G-Sec'],
        'Final Yield (%)': [final_us_10y, final_in_10y]
    })
    fig_yield = px.bar(yield_data, x='Country', y='Final Yield (%)', 
                       color='Country', title='Yield Curve Rate Comparison')
    fig_yield.update_layout(yaxis_range=[3, 8])
    st.plotly_chart(fig_yield, use_container_width=True)

st.markdown("---")

# --- Row 2: Mandates, Transmission, and Tools ---
st.subheader("Policy Mandates, Effectiveness, and Tools")
col_mandate, col_transmission, col_tools = st.columns(3)

with col_mandate:
    st.metric("India CPI (Inflation Target)", f"{final_in_cpi:.2f}%", delta=f"{final_in_cpi - INITIAL_IN_CPI:.2f}%")
    st.metric("US Unemployment Rate (Employment Target)", f"{final_us_unemp:.2f}%", delta=f"{final_us_unemp - INITIAL_US_UNEMP:.2f}%")
    st.caption("Policy differences in priority (Inflation vs. Dual Mandate).")

with col_transmission:
    st.metric("US Lending Rate Change (bps)", f"{us_lending_rate_change:.0f}", delta=f"Pass-through: {us_trans_lag}%")
    st.metric("India Lending Rate Change (bps)", f"{in_lending_rate_change:.0f}", delta=f"Pass-through: {in_trans_lag}%")
    st.caption("Highlights the Credit Transmission Lag difference.")
    
    # Line chart showing the policy vs. transmission change
    trans_data = pd.DataFrame({
        'Change (bps)': [fed_change_bps, us_lending_rate_change, rbi_change_bps, in_lending_rate_change],
        'Category': ['Fed Policy Rate', 'US Lending Rate', 'RBI Policy Rate', 'India Lending Rate'],
        'Type': ['Policy', 'Transmission', 'Policy', 'Transmission']
    })
    fig_trans = px.bar(trans_data, x='Category', y='Change (bps)', color='Type', title="Policy vs. Transmission Change")
    st.plotly_chart(fig_trans, use_container_width=True)

with col_tools:
    st.metric("Fed Balance Sheet Change (QE/QT)", f"${final_fed_bs:.0f} B", delta=f"{'QT (Shrink)' if final_fed_bs < 0 else 'QE (Expand)'}")
    st.metric("RBI CRR/SLR Change (bps)", f"{final_rbi_liquidity:.0f}", delta=f"{'Tightening' if final_rbi_liquidity > 0 else 'Easing'}")
    st.caption("Compares Fed's unconventional tool (QE/QT) to RBI's direct liquidity tool (CRR/SLR).")
