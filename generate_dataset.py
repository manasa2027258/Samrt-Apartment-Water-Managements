import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

rows = []
blocks = ["A", "B", "C", "D"]
start_time = datetime(2026, 1, 1, 0, 0)

for i in range(1000):
    block = random.choice(blocks)

    flow = random.randint(750, 950)
    pressure = round(random.uniform(3.5, 4.5), 2)
    status = "Normal"

    if random.random() < 0.12:
        flow = random.randint(250, 550)
        pressure = round(random.uniform(1.0, 2.5), 2)
        status = "Leak"

    rows.append({
        "Date_Time": start_time + timedelta(hours=i),
        "Block": block,
        "Water_Flow_LPM": flow,
        "Pressure_Bar": pressure,
        "Leakage_Status": status
    })

df = pd.DataFrame(rows)

df.to_csv("apartment_water_dataset.csv", index=False)

print("Dataset created successfully!")
print("Total records:", len(df))
print(df.head())