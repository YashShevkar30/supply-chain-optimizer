"""Streamlit supply chain analytics dashboard."""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.data.generator import generate_demand_data
from src.optimization.inventory import InventoryOptimizer

st.set_page_config(page_title="Supply Chain Optimizer", layout="wide", page_icon="📦")
st.title("📦 Supply Chain Optimization Dashboard")

@st.cache_data
def load_data():
    return generate_demand_data(10, 365)

df = load_data()
optimizer = InventoryOptimizer()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Active SKUs", df.product_id.nunique())
c2.metric("Total Demand", f"{df.demand.sum():,.0f}")
c3.metric("Avg Lead Time", f"{df.lead_time_days.mean():.0f} days")
c4.metric("Avg Reliability", f"{df.supplier_reliability.mean():.0%}")

st.markdown("---")
product = st.selectbox("Select Product", df.product_id.unique())
product_df = df[df.product_id == product].sort_values("date")

col1, col2 = st.columns(2)
with col1:
    fig = px.line(product_df, x="date", y="demand", title=f"Demand Trend: {product}")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    monthly = product_df.set_index("date").resample("M")["demand"].sum().reset_index()
    fig = px.bar(monthly, x="date", y="demand", title="Monthly Demand")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("📊 Inventory Optimization Results")
result = optimizer.optimize_product(
    product_df["demand"].tolist(),
    int(product_df["lead_time_days"].median()),
    float(product_df["unit_price"].median()),
)
for k, v in result.items():
    st.write(f"**{k.replace('_', ' ').title()}**: {v}")
