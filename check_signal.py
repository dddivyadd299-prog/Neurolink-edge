import pandas as pd

df = pd.read_csv("hardware_recording.csv")

for col in df.columns:
    print(col)
    print("Unique values:", df[col].nunique())
    print("First 10:", df[col].head(10).tolist())
    print("Last 10:", df[col].tail(10).tolist())