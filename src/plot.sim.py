import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

root_dir = Path(__file__).resolve().parent.parent
data_path = root_dir / "data" / "sim_2000_results.json"

with data_path.open("r", encoding="utf-8") as f:
    trials = json.load(f)

# Assuming each trial has a "series" list of equal length
matrix = np.array([t["series"] for t in trials])
median_path = np.median(matrix, axis=0)
p10_path = np.percentile(matrix, 10, axis=0)
p90_path = np.percentile(matrix, 90, axis=0)

plt.figure(figsize=(8, 5))
plt.plot(median_path, label="Median (50th)", linewidth=2)
plt.plot(p10_path, label="10th Percentile", linestyle="--")
plt.plot(p90_path, label="90th Percentile", linestyle="--")
plt.title("Simulated Trajectory Across 2,000 Trials")
plt.xlabel("Step / Period")
plt.ylabel("Value")
plt.legend()
plt.tight_layout()
plt.show()