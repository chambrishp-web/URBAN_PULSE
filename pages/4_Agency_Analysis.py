import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

st.title("Agency Complaint Analysis")

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="urban_pulse"
    )

    df = pd.read_sql(
        """
        SELECT agency, agency_name, created_date, closed_date
        FROM complaints
        """,
        connection
    )

    connection.close()

except mysql.connector.Error:
    st.error("Unable to connect to MySQL database.")
    st.stop()

df["created_date"] = pd.to_datetime(df["created_date"])
df["closed_date"] = pd.to_datetime(df["closed_date"])

df["resolution_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

st.subheader("Complaints Handled by Agency")

agency_counts = (
    df.groupby("agency_name")
    .size()
    .reset_index(name="total_complaints")
    .sort_values("total_complaints", ascending=False)
)

fig = px.bar(
    agency_counts.head(10),
    x="agency_name",
    y="total_complaints",
    title="Top 10 Agencies by Complaint Volume",
    hover_data=["agency_name"]
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Median Resolution Time by Agency")

valid_df = df[df["resolution_hours"] >= 0].copy()

agency_resolution = (
    valid_df.groupby("agency")
    .agg(
        total_requests=("resolution_hours", "count"),
        median_hours=("resolution_hours", "median")
    )
    .reset_index()
    .sort_values("median_hours", ascending=False)
)

fig = px.bar(
    agency_resolution.head(10),
    x="agency",
    y="median_hours",
    title="Top 10 Agencies by Median Resolution Time"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Agency Summary")

st.dataframe(
    agency_resolution,
    use_container_width=True
)
