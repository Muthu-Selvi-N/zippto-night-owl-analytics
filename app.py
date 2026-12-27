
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
    return pd.read_csv(
        "zippto_dashboard_data.csv.gz",
        compression="gzip"
    )

df = load_data()

df["created_at_ist"] = pd.to_datetime(df["created_at_ist"])
df["week"] = df["week"].astype(str)
df["city"] = df["city"].astype(str)
df["experiment_group"] = df["experiment_group"].fillna("Unknown")

st.title("🌙 Zippto Night Owl Analytics")
st.caption(
    "Night Delivery Performance | 4 Cities | Launch Period"
)

# ---------------- SIDEBAR FILTERS ----------------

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

groups = st.sidebar.multiselect(
    "Select Experiment Group",
    sorted(df["experiment_group"].unique()),
    default=sorted(df["experiment_group"].unique())
)

filtered = df[
    df["city"].isin(cities)
    & df["hour_band"].isin(bands)
    & df["week"].isin(weeks)
    & df["experiment_group"].isin(groups)
].copy()

if filtered.empty:
    st.warning("No data available for these filters.")
    st.stop()

# ---------------- KPIs ----------------

total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean()
margin = filtered["contribution_margin"].sum()
margin_per_order = filtered["contribution_margin"].mean()

on_time = (
    filtered["delivered_minutes"]
    <= filtered["promised_minutes"]
).mean() * 100

night_data = filtered[
    filtered["hour_band"] == "Night"
]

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

# ---------------- CITY PERFORMANCE ----------------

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
        city_data,
        x="city",
        y="Orders",
        title="Delivered Orders by City",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        city_data,
        x="city",
        y="Contribution",
        title="Contribution by City",
        color="Contribution",
        text_auto=".2s"
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------- NIGHT VS DAY ----------------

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
        band_data,
        x="hour_band",
        y="Orders",
        title="Night vs Day Orders",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        band_data,
        x="hour_band",
        y="Margin_per_Order",
        title="Contribution Margin per Order",
        text_auto=".2f"
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------- WEEKLY TREND ----------------

st.subheader("Weekly Order Trend")

weekly = (
    filtered.groupby(["week", "hour_band"])
    .size()
    .reset_index(name="Orders")
)

fig = px.line(
    weekly,
    x="week",
    y="Orders",
    color="hour_band",
    markers=True,
    title="Weekly Day and Night Orders"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- EXPERIMENT ANALYSIS ----------------

st.divider()
st.subheader("🧪 Free Delivery Experiment Analysis")

experiment_data = (
    filtered.groupby("experiment_group")
    .agg(
        Orders=("order_id", "count"),
        Customers=("customer_id", "nunique"),
        GMV=("gmv", "sum"),
        Contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

experiment_data["AOV"] = (
    experiment_data["GMV"] / experiment_data["Orders"]
)

experiment_data["Margin_per_Order"] = (
    experiment_data["Contribution"] / experiment_data["Orders"]
)

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        experiment_data,
        x="experiment_group",
        y="Orders",
        color="experiment_group",
        title="Orders by Experiment Group",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        experiment_data,
        x="experiment_group",
        y="Margin_per_Order",
        color="experiment_group",
        title="Margin per Order by Experiment Group",
        text_auto=".2f"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    experiment_data,
    use_container_width=True,
    hide_index=True
)

# ---------------- CUSTOMER RETENTION ----------------

st.subheader("Night Customer Retention")

st.metric(
    "Night Repeat Customer Rate",
    f"{repeat_rate:.2f}%"
)

# ---------------- CITY TABLE ----------------

st.subheader("Detailed City Metrics")

st.dataframe(
    city_data,
    use_container_width=True,
    hide_index=True
)

# ---------------- ORDER LEVEL DRILL DOWN ----------------

st.divider()
st.subheader("🔎 Order-level Drill-down")

search_order = st.text_input(
    "Search by Order ID or Customer ID"
)

detail_columns = [
    "order_id",
    "customer_id",
    "city",
    "created_at_ist",
    "hour_band",
    "experiment_group",
    "gmv",
    "discount",
    "delivery_fee",
    "contribution_margin",
    "delivered_minutes",
    "promised_minutes"
]

available_columns = [
    col for col in detail_columns if col in filtered.columns
]

order_details = filtered[available_columns].copy()

if search_order:
    search_value = search_order.strip()

    order_details = order_details[
        order_details["order_id"].astype(str).str.contains(
            search_value, case=False, na=False
        )
        | order_details["customer_id"].astype(str).str.contains(
            search_value, case=False, na=False
        )
    ]

st.caption(f"Showing {len(order_details):,} matching orders")

st.dataframe(
    order_details,
    use_container_width=True,
    hide_index=True
)

csv_data = order_details.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Order Details",
    data=csv_data,
    file_name="zippto_filtered_orders.csv",
    mime="text/csv"
)

# ---------------- FOOTER ----------------

st.caption(
    "Source: Zippto operational dataset | "
    "Night = 00:00–03:59 IST | "
    "Launch period starts 28 September 2026."
)
