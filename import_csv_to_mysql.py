import pandas as pd
import getpass
from sqlalchemy import create_engine, URL

df = pd.read_csv("urban_pulse_final.csv")

password = getpass.getpass("Enter MySQL root password: ")

connection_url = URL.create(
    drivername="mysql+mysqlconnector",
    username="root",
    password=password,
    host="localhost",
    database="urban_pulse"
)

engine = create_engine(connection_url)

df.to_sql(
    name="complaints",
    con=engine,
    if_exists="replace",
    index=False,
    chunksize=1000
)

print("CSV imported successfully!")
print("Total records:", len(df))

engine.dispose()