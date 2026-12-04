import argparse
import json

from ladder import DATA_DIR, load_inputs
from simulation import new_draws, simulate, workbook_draws


def export(paths=None, seed=2027):
    if paths:
        z = new_draws(paths, seed)
        source = f"numpy default_rng, seed {seed}"
    else:
        z = workbook_draws()
        source = "workbook stored draws (Simulation!B5:H2004)"

    sim = simulate(load_inputs(), z)

    out = {"paths": len(z), "source": source}
    out.update({name: values.tolist() for name, values in sim.items()})

    # always write into data/, no matter which folder the script is run from
    out_path = DATA_DIR / f"sim_{len(z)}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f)
    print(f"Saved {len(z):,} paths ({source}) to {out_path}")
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--paths", type=int, help="draw new random paths instead of using the workbook's")
    parser.add_argument("--seed", type=int, default=2027)
    args = parser.parse_args()
    export(args.paths, args.seed)
