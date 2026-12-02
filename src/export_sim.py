import json
from pathlib import Path
from simulation import simulate_paths


def export_to_json(filepath: str = "sim_2000.json", trials: int = 2000, seed: int = 42) -> Path:
    """Run Monte Carlo simulation and export all raw paths to a JSON file."""
    sim_data = simulate_paths(trials=trials, seed=seed)
    out_path = Path(filepath)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(sim_data, f, indent=2)
    print(f"Exported {trials} trials across {len(sim_data)} metrics to {out_path.resolve()}")
    return out_path


if __name__ == "__main__":
    export_to_json()
