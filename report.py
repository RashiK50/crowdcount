import pandas as pd
import matplotlib.pyplot as plt

columns = ["time", "zone", "zone_count", "entry", "exit", "total_people"]

df = pd.read_csv("crowd_data.csv", names=columns)

print(df.head())

print("\nTotal Visitors:", df["entry"].sum())

peak = df.sort_values("total_people", ascending=False)

print("\nPeak Crowd Times:")
print(peak.head())

# Crowd trend
plt.plot(df["total_people"])
plt.title("Crowd Trend Over Time")
plt.xlabel("Frame Index")
plt.ylabel("People Count")
plt.show()

# Zone usage
zone_data = df.groupby("zone")["zone_count"].sum()

zone_data.plot(kind="bar", title="Zone Usage")
plt.show()