import json
import sys

import matplotlib.pyplot as plt
import numpy as np

from ladder import DATA_DIR

paths = sys.argv[1] if len(sys.argv) > 1 else "2000"
data_path = DATA_DIR / f"sim_{paths}.json"
out_path = DATA_DIR / f"sim_{paths}_distributions.png"

with open(data_path, encoding="utf-8") as f:
    sim = json.load(f)

# skip the "paths" and "source" labels, only plot the lists of numbers
series = {k: np.array(v) for k, v in sim.items() if isinstance(v, list)}

cols = 2
rows = (len(series) + cols - 1) // cols
fig, axes = plt.subplots(rows, cols, figsize=(12, 3.5 * rows))
axes = axes.ravel()

for ax, (name, values) in zip(axes, series.items()):
    p10, p50, p90 = np.percentile(values, [10, 50, 90])
    ax.hist(values, bins=35, edgecolor="black", alpha=0.75)
    ax.axvline(p50, color="red", linewidth=1.8, label=f"Median ${p50:,.0f}")
    ax.axvline(p10, color="orange", linestyle="--", linewidth=1.2, label=f"P10 ${p10:,.0f}")
    ax.axvline(p90, color="green", linestyle="--", linewidth=1.2, label=f"P90 ${p90:,.0f}")
    ax.set_title(name)
    ax.set_ylabel("Paths")
    ax.legend(fontsize=8)

for ax in axes[len(series):]:
    ax.set_visible(False)

fig.suptitle(f"Monte Carlo simulation ({sim['paths']:,} paths)", fontsize=14)
fig.tight_layout()
fig.savefig(out_path, dpi=300)
print(f"Saved chart to {out_path}")
