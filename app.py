
import os
import streamlit as st
import pandas as pd
import mysql.connector

# Page settings
st.set_page_config(
    page_title="URBAN PULSE Dashboard",
    layout="wide"
)

# Dashboard title
st.title("URBAN PULSE")
st.subheader("NYC 311 Complaint Analysis Dashboard")

connection = None
try:
    connection = mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        user=os.environ.get("MYSQL_USER", "root"),
        password="root",
        database=os.environ.get("MYSQL_DATABASE", "urban_pulse"),
    )
    df = pd.read_sql("SELECT * FROM complaints", connection)
except mysql.connector.Error as error:
    st.error(f"MySQL connection failed: {error}")
    st.stop()
finally:
    if connection is not None:
        connection.close()

# Convert date columns
df["created_date"] = pd.to_datetime(
    df["created_date"], errors="coerce"
)

df["closed_date"] = pd.to_datetime(
    df["closed_date"], errors="coerce"
)

# Calculate resolution time
df["resolution_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

# Dashboard filters
st.sidebar.header("Dashboard Filters")

if df.empty:
    st.error("The complaints table contains no records.")
    st.stop()

valid_created_dates = df["created_date"].dropna()
if valid_created_dates.empty:
    st.error("The complaints table has no valid created_date values.")
    st.stop()

min_date = valid_created_dates.min().date()
max_date = valid_created_dates.max().date()

start_date = st.sidebar.date_input(
    "Start Date", min_date,
    min_value=min_date, max_value=max_date
)

end_date = st.sidebar.date_input(
    "End Date", max_date,
    min_value=min_date, max_value=max_date
)

boroughs = sorted(df["borough"].dropna().unique())

selected_boroughs = st.sidebar.multiselect(
    "Select Borough",
    boroughs,
    default=boroughs
)

complaint_types = sorted(
    df["complaint_type"].dropna().unique()
)

selected_types = st.sidebar.multiselect(
    "Select Complaint Type",
    complaint_types,
    default=complaint_types
)

if start_date > end_date:
    st.error("Start Date cannot be after End Date.")
    st.stop()

# Apply filters
filtered_df = df[
    (df["created_date"].dt.date >= start_date) &
    (df["created_date"].dt.date <= end_date) &
    (df["borough"].isin(selected_boroughs)) &
    (df["complaint_type"].isin(selected_types))
].copy()

# Calculate KPIs
total_requests = filtered_df["unique_key"].nunique()

closed_requests = (
    filtered_df["status"].fillna("").str.strip().str.lower()
    == "closed"
).sum()

closure_rate = (
    closed_requests / len(filtered_df) * 100
    if len(filtered_df) > 0 else 0
)

open_requests = len(filtered_df) - closed_requests

valid_resolution = filtered_df[
    filtered_df["resolution_hours"] >= 0
]

median_resolution = (
    valid_resolution["resolution_hours"].median()
    if not valid_resolution.empty else 0
)

over_72 = (
    (valid_resolution["resolution_hours"] > 72).mean() * 100
    if not valid_resolution.empty else 0
)

# Display KPIs
st.success("MySQL Database Connected Successfully!")

st.header("Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Requests", total_requests)
col2.metric("Recorded Closure %", f"{closure_rate:.2f}%")
col3.metric("Open Requests", open_requests)
col4.metric("Median Resolution", f"{median_resolution:.2f} hrs")
col5.metric("Over 72 Hours", f"{over_72:.2f}%")

# Dataset preview
st.header("Filtered Dataset Preview")

st.write("Filtered Records:", len(filtered_df))

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

# Complaint type analysis
st.header("Complaint Type Analysis")

if not filtered_df.empty:
    complaint_counts = (
        filtered_df["complaint_type"]
        .value_counts()
        .head(10)
    )

    st.bar_chart(complaint_counts)

# Borough analysis
st.header("Borough-wise Complaint Analysis")

if not filtered_df.empty:
    borough_counts = filtered_df["borough"].value_counts()

    st.bar_chart(borough_counts)

# Resolution analysis
st.header("Resolution Time Analysis")

if not valid_resolution.empty:
    st.write("Median Resolution Time by Complaint Type")

    resolution_summary = (
        valid_resolution.groupby("complaint_type")
        ["resolution_hours"]
        .median()
        .sort_values(ascending=False)
        .head(10)
    )

    st.bar_chart(resolution_summary)

else:
    st.info("No valid resolution records found for these filters.")
