from sklearn.ensemble import IsolationForest
import numpy as np

# Demo water-flow data (simulated, no physical sensors)
data = np.array([
    [120, 3.2],
    [125, 3.1],
    [118, 3.3],
    [122, 3.2],
    [180, 1.5],
    [190, 1.2]
])

model = IsolationForest(
    contamination=0.3,
    random_state=42
)

model.fit(data)

flow = float(input("Enter water flow: "))
pressure = float(input("Enter water pressure: "))

result = model.predict([[flow, pressure]])

if result[0] == -1:
    print("AI Result: Possible Water Leakage")
else:
    print("AI Result: Normal Water Flow")