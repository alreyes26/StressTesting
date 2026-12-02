import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

root_dir = Path(__file__).resolve().parent.parent
data_path = root_dir / "data" / "sim_2000_results.json"

with data_path.open("r", encoding="utf-8") as f:
    trials = json.load(f)

