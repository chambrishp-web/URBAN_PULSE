import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

st.title("Time-Based Complaint Analysis")

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="urban_pulse"
    )

    df = pd.read_sql(
        "SELECT created_date FROM complaints",
        connection
    )

    connection.close()

except mysql.connector.Error:
    st.error("Unable to connect to MySQL database.")
    st.stop()

df["created_date"] = pd.to_datetime(df["created_date"])
df = df.dropna(subset=["created_date"])

# Monthly analysis
df["month"] = df["created_date"].dt.month_name()

monthly_data = (
    df.groupby("month")
    .size()
    .reset_index(name="total_complaints")
)

month_order = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]

monthly_data["month"] = pd.Categorical(
    monthly_data["month"],
    categories=month_order,
    ordered=True
)

monthly_data = monthly_data.sort_values("month")

st.subheader("Monthly Complaint Distribution")

fig = px.bar(
    monthly_data,
    x="month",
    y="total_complaints",
    title="Complaints by Month"
)

st.plotly_chart(fig, use_container_width=True)

# Weekday analysis
df["weekday"] = df["created_date"].dt.day_name()

weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_data = (
    df.groupby("weekday")
    .size()
    .reindex(weekday_order)
    .reset_index(name="total_complaints")
)

st.subheader("Complaints by Day of Week")

fig = px.bar(
    weekday_data,
    x="weekday",
    y="total_complaints",
    title="Weekly Complaint Distribution"
)

st.plotly_chart(fig, use_container_width=True)

# Hourly analysis
df["hour"] = df["created_date"].dt.hour

hourly_data = (
    df.groupby("hour")
    .size()
    .reset_index(name="total_complaints")
)

st.subheader("Complaints by Hour")

fig = px.bar(
    hourly_data,
    x="hour",
    y="total_complaints",
    title="Hourly Complaint Distribution"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Time Analysis Summary")

st.write("Monthly Summary")
st.dataframe(monthly_data, use_container_width=True)

st.write("Weekday Summary")
st.dataframe(weekday_data, use_container_width=True)

st.write("Hourly Summary")
st.dataframe(hourly_data, use_container_width=True)
