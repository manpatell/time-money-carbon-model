"""
Day 06 — Multi-Dimensional Cost Model: Time × Money × Carbon
Theme: Green AI / Research
Tags: green-ai, cost-model, research, streamlit

Demonstrates: The DaMoOp-inspired tri-objective trade-off framework
balancing query latency, cloud billing, and carbon footprint — directly
aligned with Man Patel's DVRC research work.
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

st.set_page_config(page_title="Time × Money × Carbon Model", page_icon="⚖️", layout="wide")
st.title("⚖️ Multi-Dimensional Cost Model")
st.subheader("Time × Money × Carbon — Inspired by DaMoOp & FACT-DM Frameworks")
st.markdown("Find the optimal NoSQL data model balancing **query performance**, **cloud cost**, and **carbon footprint**.")

# ── Sidebar weights ────────────────────────────────────────────────────────────
st.sidebar.header("🎯 Objective Weights")
st.sidebar.markdown("Set how much you care about each dimension:")
w_time   = st.sidebar.slider("⏱ Time (latency) weight",    0.0, 1.0, 0.4, 0.05)
w_money  = st.sidebar.slider("💰 Money (cost) weight",      0.0, 1.0, 0.3, 0.05)
w_carbon = st.sidebar.slider("🌱 Carbon (footprint) weight",0.0, 1.0, 0.3, 0.05)
total_w = w_time + w_money + w_carbon

if abs(total_w - 1.0) > 0.01:
    st.sidebar.warning(f"Weights sum to {total_w:.2f}. Normalizing automatically.")
    w_time /= total_w; w_money /= total_w; w_carbon /= total_w

st.sidebar.divider()
st.sidebar.header("☁️ Cloud Config")
region = st.sidebar.selectbox("Cloud region", ["EU West", "US East", "Asia Pacific"])
read_qps = st.sidebar.slider("Read queries/sec", 10, 10000, 500)
CARBON_INTENSITY = {"EU West": 0.233, "US East": 0.386, "Asia Pacific": 0.555}
ci = CARBON_INTENSITY[region]

# ── Data models ────────────────────────────────────────────────────────────────
DATA_MODELS = {
    "Embedded Document":       {"read_ms": 1.2,  "write_ms": 4.0,  "storage_gb": 2.1,  "cpu_cores": 2},
    "Referenced Document":     {"read_ms": 8.4,  "write_ms": 1.2,  "storage_gb": 1.0,  "cpu_cores": 1},
    "Hybrid Document":         {"read_ms": 2.8,  "write_ms": 2.1,  "storage_gb": 1.5,  "cpu_cores": 2},
    "Wide-Column (Cassandra)": {"read_ms": 3.1,  "write_ms": 1.8,  "storage_gb": 1.8,  "cpu_cores": 4},
    "Key-Value (Redis)":       {"read_ms": 0.5,  "write_ms": 0.8,  "storage_gb": 3.5,  "cpu_cores": 2},
    "Time-Series optimized":   {"read_ms": 1.8,  "write_ms": 1.1,  "storage_gb": 1.2,  "cpu_cores": 3},
    "Graph (Neo4j-style)":     {"read_ms": 15.0, "write_ms": 6.0,  "storage_gb": 2.8,  "cpu_cores": 4},
}

rows = []
for model, m in DATA_MODELS.items():
    # Time score: weighted read latency at given QPS
    time_score = m["read_ms"]

    # Money: storage + compute cost per month
    storage_cost = m["storage_gb"] * 0.023 * 30       # $0.023/GB/month
    compute_cost = m["cpu_cores"] * 0.048 * 24 * 30   # $0.048/core/hr
    money_score  = storage_cost + compute_cost

    # Carbon: energy from CPU cores + QPS factor
    energy_kwh = m["cpu_cores"] * 0.1 * 24 * 30 * (1 + read_qps / 10000)
    carbon_score = energy_kwh * ci

    rows.append({"Model": model, "Latency (ms)": time_score, "Monthly Cost ($)": round(money_score, 2),
                 "Carbon (kg CO₂)": round(carbon_score, 2)})

df = pd.DataFrame(rows)

# Normalize 0-1 (lower = better for all)
for col in ["Latency (ms)", "Monthly Cost ($)", "Carbon (kg CO₂)"]:
    mn, mx = df[col].min(), df[col].max()
    df[f"{col}_norm"] = (df[col] - mn) / (mx - mn + 1e-9)

df["Composite Score"] = (
    w_time   * df["Latency (ms)_norm"] +
    w_money  * df["Monthly Cost ($)_norm"] +
    w_carbon * df["Carbon (kg CO₂)_norm"]
)
df["Score (lower=better)"] = df["Composite Score"].round(4)
df = df.sort_values("Score (lower=better)")
best_model = df.iloc[0]["Model"]

# ── KPIs ───────────────────────────────────────────────────────────────────────
st.success(f"🏆 **Optimal model for your weights:** {best_model}")
c1, c2, c3 = st.columns(3)
best = df.iloc[0]
c1.metric("⏱ Latency",       f"{best['Latency (ms)']} ms")
c2.metric("💰 Monthly cost",  f"${best['Monthly Cost ($)']}")
c3.metric("🌱 Carbon/month",  f"{best['Carbon (kg CO₂)']} kg")

st.divider()

# ── Charts ─────────────────────────────────────────────────────────────────────
col_a, col_b = st.columns(2)
COLORS = ["#1D9E75" if i == 0 else "#378ADD" for i in range(len(df))]

with col_a:
    st.subheader("🏅 Composite Score (lower = better)")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(df["Model"], df["Score (lower=better)"], color=COLORS[::-1])
    ax.set_xlabel("Composite Score")
    ax.invert_yaxis()
    plt.tight_layout()
    st.pyplot(fig)

with col_b:
    st.subheader("🕸️ Radar: Top 3 Models")
    top3 = df.head(3)
    categories = ["Latency", "Cost", "Carbon"]
    angles = np.linspace(0, 2*np.pi, len(categories), endpoint=False).tolist()
    angles += angles[:1]
    fig2, ax2 = plt.subplots(figsize=(5, 4), subplot_kw=dict(polar=True))
    radar_colors = ["#1D9E75", "#378ADD", "#7F77DD"]
    for idx, (_, row) in enumerate(top3.iterrows()):
        vals = [row["Latency (ms)_norm"], row["Monthly Cost ($)_norm"], row["Carbon (kg CO₂)_norm"]]
        vals += vals[:1]
        ax2.plot(angles, vals, color=radar_colors[idx], linewidth=2, label=row["Model"].split()[0])
        ax2.fill(angles, vals, color=radar_colors[idx], alpha=0.15)
    ax2.set_xticks(angles[:-1]); ax2.set_xticklabels(categories)
    ax2.legend(loc="upper right", fontsize=8)
    plt.tight_layout()
    st.pyplot(fig2)

# ── Full table ─────────────────────────────────────────────────────────────────
st.subheader("📋 Full Comparison")
display_cols = ["Model", "Latency (ms)", "Monthly Cost ($)", "Carbon (kg CO₂)", "Score (lower=better)"]
st.dataframe(df[display_cols].style.highlight_min(subset=["Score (lower=better)"], color="#d4edda"), use_container_width=True)
st.caption(f"Weights — Time: {w_time:.2f} | Money: {w_money:.2f} | Carbon: {w_carbon:.2f} | Region: {region} ({ci} kg CO₂/kWh)")
