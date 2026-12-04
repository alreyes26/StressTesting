import json
from pathlib import Path

from simulation import simulate_paths

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def export_to_json(filepath=DATA_DIR / "sim_2000.json", trials=2000, seed=42):
    sim_data = simulate_paths(trials=trials, seed=seed)
    out_path = Path(filepath)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(sim_data, f, indent=2)
    print(f"Exported {trials} trials across {len(sim_data)} metrics to {out_path.resolve()}")
    return out_path


if __name__ == "__main__":
    export_to_json()
