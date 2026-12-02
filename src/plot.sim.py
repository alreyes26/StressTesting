import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

root_dir = Path(__file__).resolve().parent.parent
data_path = root_dir / "data" / "sim_2000.json"
output_path = root_dir / "data" / "sim_2000_distributions.png"

with data_path.open("r", encoding="utf-8") as f:
    sim_data = json.load(f)

keys = list(sim_data.keys())
print("Loaded keys:", keys)
print("Sample lengths:", {k: len(v) if isinstance(v, list) else type(v) for k, v in sim_data.items()})

# Filter to numeric lists so non-list entries won't crash plotting
plottable = {
    k: np.asarray(v, dtype=float)
    for k, v in sim_data.items()
    if isinstance(v, list) and len(v) > 0
}

cols = 2
rows = (len(plottable) + cols - 1) // cols

fig, axes = plt.subplots(rows, cols, figsize=(12, 3.5 * rows))
axes = np.atleast_1d(axes).ravel()

for ax, (key, values) in zip(axes, plottable.items()):
    p50 = np.median(values)
    p10, p90 = np.percentile(values, [10, 90])

    ax.hist(values, bins=35, edgecolor="black", alpha=0.75)
    ax.axvline(p50, color="red", linewidth=1.8, label=f"Median: {p50:,.2f}")
    ax.axvline(p10, color="orange", linestyle="--", linewidth=1.2, label=f"P10: {p10:,.2f}")
    ax.axvline(p90, color="green", linestyle="--", linewidth=1.2, label=f"P90: {p90:,.2f}")
    ax.set_title(key)
    ax.set_ylabel("Trials")
    ax.legend(fontsize=8)

# Hide any extra subplot boxes if the count is odd
for ax in axes[len(plottable):]:
    ax.set_visible(False)

fig.suptitle("Monte Carlo Simulation Distributions (2,000 Trials)", fontsize=14)
fig.tight_layout()
plt.savefig(output_path, dpi=300)
print(f"Saved chart to {output_path}")