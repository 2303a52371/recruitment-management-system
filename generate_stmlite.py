import pandas as pd

# Load CSV
df = pd.read_csv("rms_stories.csv")
print("Stories loaded:", len(df))
print(df.head())

# Convert CSV to JSON (optional export)
df.to_json("rms_stories.json", orient="records", indent=2)

print("✅ Exported to rms_stories.json")
