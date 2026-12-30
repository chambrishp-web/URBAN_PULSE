import streamlit as st
import pandas as pd
import mysql.connector

st.title("Final Insights and Findings")

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="urban_pulse"
    )

    df = pd.read_sql(
        """
        SELECT unique_key, status, borough, complaint_type,
               agency, created_date, closed_date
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

valid_df = df[df["resolution_hours"] >= 0]

st.subheader("Key Findings")

col1, col2, col3 = st.columns(3)

col1.metric("Total Complaints", df["unique_key"].nunique())

col2.metric(
    "Median Resolution",
    f"{valid_df['resolution_hours'].median():.2f} hours"
)

col3.metric(
    "Recorded Closure",
    f"{(df['status'].str.strip().str.lower() == 'closed').mean() * 100:.2f}%"
)

st.subheader("1. Complaint Status")

status_data = df["status"].value_counts().reset_index()
status_data.columns = ["status", "total_complaints"]

st.dataframe(status_data, use_container_width=True)

st.subheader("2. Top 10 Complaint Categories")

category_data = (
    df["complaint_type"]
    .value_counts()
    .head(10)
    .reset_index()
)

category_data.columns = ["complaint_type", "total_complaints"]

st.dataframe(category_data, use_container_width=True)

st.subheader("3. Borough with Highest Complaints")

borough_data = df["borough"].value_counts()

st.write(
    f"**{borough_data.index[0]}** has the highest recorded complaint count "
    f"with **{borough_data.iloc[0]:,} complaints**."
)

st.subheader("4. Agency Handling Most Complaints")

agency_data = df["agency"].value_counts()

st.write(
    f"**{agency_data.index[0]}** handled the highest number of records: "
    f"**{agency_data.iloc[0]:,} complaints**."
)

st.subheader("5. Resolution Time Findings")

st.write(
    f"The median resolution time is "
    f"**{valid_df['resolution_hours'].median():.2f} hours**."
)

st.write(
    "Resolution times vary considerably. Some complaints take much longer "
    "to resolve than others."
)

st.subheader("Conclusion")

st.write(
    """
    The URBAN PULSE project analyses NYC 311 complaint records using Python,
    MySQL and Streamlit.

    The analysis covers complaint status, resolution time, borough-wise
    distribution, complaint categories, agency performance and time-based
    patterns.

    The dashboard helps users explore complaint records and understand
    the patterns within the selected dataset.

    Note: The dataset contains 50,000 sampled records. Monthly and hourly
    results should not be treated as representative of all NYC complaints.
    """
)
