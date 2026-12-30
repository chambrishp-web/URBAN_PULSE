
import streamlit as st
import pandas as pd
import mysql.connector

st.set_page_config(
    page_title="Complaint Analysis",
    layout="wide"
)

st.title("Complaint Analysis")

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="urban_pulse"
    )

    df = pd.read_sql(
        "SELECT * FROM complaints",
        connection
    )

    connection.close()

except mysql.connector.Error:
    st.error("Unable to connect to MySQL database.")
    st.stop()

# Complaint category analysis
st.header("Top 10 Complaint Categories")

complaint_counts = (
    df["complaint_type"]
    .value_counts()
    .head(10)
)

st.bar_chart(complaint_counts)

# Borough analysis
st.header("Borough-wise Complaint Count")

borough_counts = df["borough"].value_counts()

st.bar_chart(borough_counts)

# Display summary
st.header("Complaint Summary")

st.write("Total complaints:", len(df))
st.write("Number of complaint categories:", df["complaint_type"].nunique())
st.write("Number of boroughs:", df["borough"].nunique())
