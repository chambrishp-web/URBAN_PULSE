import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

st.title("Geographic Complaint Analysis")

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="urban_pulse"
    )

    df = pd.read_sql(
        "SELECT borough, complaint_type, latitude, longitude FROM complaints",
        connection
    )

    connection.close()

except mysql.connector.Error:
    st.error("Unable to connect to MySQL database.")
    st.stop()

df = df.dropna(subset=["latitude", "longitude"])

st.subheader("Complaints by Borough")

borough_counts = (
    df.groupby("borough")
    .size()
    .reset_index(name="total_complaints")
    .sort_values("total_complaints", ascending=False)
)

fig = px.bar(
    borough_counts,
    x="borough",
    y="total_complaints",
    title="Complaint Distribution by Borough"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Geographic Complaint Locations")

fig = px.scatter_map(
    df,
    lat="latitude",
    lon="longitude",
    color="borough",
    hover_name="complaint_type",
    zoom=9,
    height=600
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Borough Summary")

st.dataframe(borough_counts, use_container_width=True)
