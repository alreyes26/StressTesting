import json
import math
import random
from typing import Dict, List


def percentile(sorted_values: List[float], p: float) -> float:
    """Linear interpolation percentile (0 to 100)."""
    n = len(sorted_values)
    pos = (p / 100.0) * (n - 1)
    low = int(math.floor(pos))
    high = int(math.ceil(pos))
    if low == high:
        return sorted_values[low]
    frac = pos - low
    return sorted_values[low] * (1.0 - frac) + sorted_values[high] * frac


def simulate_paths(
    trials: int = 2000,
    seed: int = 42,
    init_growth_2027: float = 102438.0,
    log_mu: float = 0.0733,
    log_sigma: float = 0.1352,
    base_cost_2028: float = 121691.0,
    cash_2028_plus_2027_leftover: float = 121691.0 + 39596.0,
    yield_vol_2028: float = 0.01,
    floor_share: float = 1.0 / 3.0,
    floor_yield: float = 0.04,
    contrib_share_of_growth_2033: float = 0.50,
    inflation: float = 0.03,
) -> Dict[str, List[float]]:
    """Run 2,000 Monte Carlo paths matching the Simulation tab columns."""
    rng = random.Random(seed)

    out: Dict[str, List[float]] = {
        "cost_2028": [],
        "growth_2028": [],
        "growth_2031": [],
        "floor_2033": [],
        "growth_2033": [],
        "contribution_2033": [],
        "flexibility_2033": [],
        "contribution_today": [],
    }

    for _ in range(trials):
        # 6 annual market shocks (2027..2032) + 1 yield shock for Jan 2028
        z_years = [rng.gauss(0.0, 1.0) for _ in range(6)]
        z_yield = rng.gauss(0.0, 1.0)

        factors = [math.exp(log_mu + log_sigma * z) for z in z_years]
        yield_change = yield_vol_2028 * z_yield

        # Approximate ladder completion cost shift from 2028 yield change
        cost_2028 = base_cost_2028 * math.exp(-7.5 * yield_change)

        # 2027 -> 2028
        growth_2028 = init_growth_2027 * factors[0] + (cash_2028_plus_2027_leftover - cost_2028)

        # 2028 -> 2031 (3 years: 2028, 2029, 2030)
        growth_2031 = growth_2028 * factors[1] * factors[2] * factors[3]

        # 2031 -> 2033
        floor_2033 = (growth_2031 * floor_share) * ((1.0 + floor_yield) ** 2)
        growth_2033 = (growth_2031 * (1.0 - floor_share)) * factors[4] * factors[5]

        contrib_2033 = floor_2033 + contrib_share_of_growth_2033 * growth_2033
        flex_2033 = growth_2033 * (1.0 - contrib_share_of_growth_2033)
        contrib_today = contrib_2033 / ((1.0 + inflation) ** 6)

        out["cost_2028"].append(cost_2028)
        out["growth_2028"].append(growth_2028)
        out["growth_2031"].append(growth_2031)
        out["floor_2033"].append(floor_2033)
        out["growth_2033"].append(growth_2033)
        out["contribution_2033"].append(contrib_2033)
        out["flexibility_2033"].append(flex_2033)
        out["contribution_today"].append(contrib_today)

    return out


def print_summary(sim: Dict[str, List[float]]) -> None:
    pcts = [5, 10, 25, 50, 75, 90, 95]
    for key, vals in sim.items():
        s = sorted(vals)
        mean_val = sum(s) / len(s)
        row = " | ".join(f"P{p}: ${percentile(s, p):,.0f}" for p in pcts)
        print(f"{key:20s} | Avg: ${mean_val:,.0f} | {row}")


if __name__ == "__main__":
    sim_data = simulate_paths()
    print_summary(sim_data)