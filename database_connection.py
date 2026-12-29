import mysql.connector

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="urban_pulse"
)

if connection.is_connected():
    print("MySQL Database Connected Successfully!")

connection.close()