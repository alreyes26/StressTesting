import argparse
import csv

import numpy as np

from ladder import DATA_DIR, build_ladder, load_inputs
from projection import money_for_growth_2028, sleeve_stats


def workbook_draws():
    # the 2,000 x 7 standard normal draws stored in Simulation!B5:H2004
    with open(DATA_DIR / "workbook_draws.csv", encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    return np.array(rows, dtype=float)


def new_draws(paths, seed):
    return np.random.default_rng(seed).standard_normal((paths, 7))


def simulate(inputs, z, floor_share=None):
    """z has one row per path: six yearly market shocks (2027-2032), then the 2028 yield shock."""
    g = inputs["growth_sleeve"]
    rates = inputs["rates_and_fees"]
    if floor_share is None:
        floor_share = g["default_floor_share"]
    give_share = g["contribution_share"]
    s = sleeve_stats(inputs)

    growth = np.exp(s["mu"] + s["sigma"] * z[:, :6])   # one growth factor per year
    yield_change = rates["yield_vol_2028"] * z[:, 6]

    # rebuild the completion cost rung by rung for each path's yield change
    ladder = build_ladder(inputs)
    cost_2028 = np.zeros(len(z))
    for r in ladder:
        cost_2028 += r["still_needed"] / (1 + r["yield"] + yield_change) ** (r["years"] - 1)

    sleeve_2028 = (inputs["holdings_2027"]["growth_sleeve_cost"] * growth[:, 0]
                   + money_for_growth_2028(inputs, cost_2028))
    sleeve_2031 = sleeve_2028 * growth[:, 1] * growth[:, 2] * growth[:, 3]

    floor_2033 = sleeve_2031 * floor_share * (1 + rates["floor_rate"]) ** 2
    sleeve_2033 = sleeve_2031 * (1 - floor_share) * growth[:, 4] * growth[:, 5]
    contribution = floor_2033 + give_share * sleeve_2033

    # 2031 view: pretend the sleeve landed exactly on its median in Jan 2031,
    # so only the 2031 and 2032 markets are still unknown
    median_2031 = np.percentile(sleeve_2031, 50)
    view_2031 = median_2031 * (floor_share * (1 + rates["floor_rate"]) ** 2
                               + give_share * (1 - floor_share) * growth[:, 4] * growth[:, 5])

    return {
        "cost_2028": cost_2028,
        "sleeve_2028": sleeve_2028,
        "sleeve_2031": sleeve_2031,
        "floor_2033": floor_2033,
        "sleeve_2033": sleeve_2033,
        "contribution": contribution,
        "kept_invested": (1 - give_share) * sleeve_2033,
        "contribution_2027_dollars": contribution / (1 + rates["inflation"]) ** 6,
        "view_2031": view_2031,
    }


def print_summary(sim):
    # np.percentile's default (linear) is the same method as Excel's PERCENTILE
    pcts = [5, 10, 25, 50, 75, 90, 95]
    print(f"{'':<27}" + "".join(f"{'P' + str(p):>10}" for p in pcts) + f"{'Average':>10}")
    for name, values in sim.items():
        row = "".join(f"{v:>10,.0f}" for v in np.percentile(values, pcts))
        print(f"{name:<27}{row}{values.mean():>10,.0f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--paths", type=int, help="draw new random paths instead of using the workbook's")
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--floor", type=float, help="floor share, e.g. 0.2 or 0.5")
    args = parser.parse_args()

    inputs = load_inputs()
    if args.paths:
        z = new_draws(args.paths, args.seed)
        print(f"{args.paths:,} new paths, seed {args.seed}")
    else:
        z = workbook_draws()
        print(f"{len(z):,} paths from the workbook's stored draws")

    sim = simulate(inputs, z, floor_share=args.floor)
    print_summary(sim)

    floor = inputs["growth_sleeve"]["default_floor_share"] if args.floor is None else args.floor
    median_2031 = np.percentile(sim["sleeve_2031"], 50)
    guaranteed = median_2031 * floor * (1 + inputs["rates_and_fees"]["floor_rate"]) ** 2
    low, mid, high = np.percentile(sim["view_2031"], [10, 50, 90])
    print()
    print(f"2031 view (sleeve at its median, ${median_2031:,.0f}):")
    for label, value in [("guaranteed", guaranteed), ("low (P10)", low), ("expected", mid), ("high (P90)", high)]:
        print(f"  {label:<12}${value:>10,.0f}  {value / median_2031:>5.0%} of the Jan 2031 sleeve")
