
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

@st.cache_data
def load_data():
    return pd.read_csv("zippto_dashboard_data.csv.gz",compression="gzip")

df = load_data()
df["created_at_ist"] = pd.to_datetime(df["created_at_ist"])
df["week"] = df["week"].astype(str)
df["city"] = df["city"].astype(str)

st.title("🌙 Zippto Night Owl Analytics")
st.caption("Night Delivery Performance | 4 Cities | Launch Period")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = st.sidebar.multiselect(
    "Select City",
    sorted(df["city"].unique()),
    default=sorted(df["city"].unique())
)

bands = st.sidebar.multiselect(
    "Select Hour Band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

weeks = st.sidebar.multiselect(
    "Select Week",
    sorted(df["week"].unique()),
    default=sorted(df["week"].unique())
)

filtered = df[
    df["city"].isin(cities)
    & df["hour_band"].isin(bands)
    & df["week"].isin(weeks)
].copy()

if filtered.empty:
    st.warning("No data available for these filters.")
    st.stop()

# KPIs
total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean()
margin = filtered["contribution_margin"].sum()
margin_per_order = filtered["contribution_margin"].mean()

on_time = (
    filtered["delivered_minutes"]
    <= filtered["promised_minutes"]
).mean() * 100

night_data = filtered[filtered["hour_band"] == "Night"]
night_customers = night_data.groupby("customer_id").size()
repeat_rate = (
    (night_customers >= 2).sum() / len(night_customers) * 100
    if len(night_customers) else 0
)

st.subheader("Key Performance Indicators")

c1, c2, c3 = st.columns(3)
c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Total GMV", f"₹{total_gmv:,.0f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")

c4, c5, c6 = st.columns(3)
c4.metric("Contribution Margin", f"₹{margin:,.0f}")
c5.metric("Margin per Order", f"₹{margin_per_order:,.2f}")
c6.metric("On-time Delivery", f"{on_time:.2f}%")

st.divider()

# City performance
st.subheader("City-wise Performance")

city_data = (
    filtered.groupby("city")
    .agg(
        Orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        Contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        city_data, x="city", y="Orders",
        title="Delivered Orders by City",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        city_data, x="city", y="Contribution",
        title="Contribution by City",
        color="Contribution",
        text_auto=".2s"
    )
    st.plotly_chart(fig, use_container_width=True)

# Night vs Day
st.subheader("Night vs Day Analysis")

band_data = (
    filtered.groupby("hour_band")
    .agg(
        Orders=("order_id", "count"),
        AOV=("gmv", "mean"),
        Margin_per_Order=("contribution_margin", "mean")
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        band_data, x="hour_band", y="Orders",
        title="Night vs Day Orders",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        band_data, x="hour_band", y="Margin_per_Order",
        title="Contribution Margin per Order",
        text_auto=".2f"
    )
    st.plotly_chart(fig, use_container_width=True)

# Weekly trend
st.subheader("Weekly Order Trend")

weekly = (
    filtered.groupby(["week", "hour_band"])
    .size()
    .reset_index(name="Orders")
)

fig = px.line(
    weekly, x="week", y="Orders",
    color="hour_band", markers=True,
    title="Weekly Day and Night Orders"
)
st.plotly_chart(fig, use_container_width=True)

# Repeat rate
st.subheader("Night Customer Retention")
st.metric("Night Repeat Customer Rate", f"{repeat_rate:.2f}%")

# Detailed table
st.subheader("Detailed City Metrics")
st.dataframe(city_data, use_container_width=True)

st.caption(
    "Source: Zippto operational dataset | "
    "Night = 00:00–03:59 IST | "
    "Launch period starts 28 September 2026."
)
