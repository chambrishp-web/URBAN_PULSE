import pandas as pd

df = pd.read_csv("urban_pulse_final.csv")

print("Dataset Shape:", df.shape)
print("\nColumn Names:")
print(df.columns.tolist())