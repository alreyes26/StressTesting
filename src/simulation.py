import json
import math
import random
from typing import Dict, List, Tuple


def load_inputs(path: str = "inputs.json") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def percentile(sorted_vals: List[float], p: float) -> float:
    """Linear interpolation percentile matching Excel PERCENTILE.INC."""
    n = len(sorted_vals)
    idx = (p / 100.0) * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    weight = idx - lo
    return sorted_vals[lo] * (1.0 - weight) + sorted_vals[hi] * weight


def run_monte_carlo(
    inputs: dict,
    base_ladder_2028_cost: float,
    trials: int = 2000,
    seed: int = 42,
) -> Dict[str, List[float]]:
    random.seed(seed)

    mu: float = inputs["sleeve_log_mean"]          # e.g., ln(1 + 0.0759) or workbook mu
    sigma: float = inputs["sleeve_volatility"]     # computed from weights, vols, and correlations
    floor_share: float = inputs.get("floor_share", 1.0 / 3.0)
    floor_yield: float = inputs["floor_yield"]     # 0.04
    inflation: float = inputs.get("inflation", 0.03)
    contrib_share: float = inputs.get("facility_share", 2.0 / 3.0)  # portion of 2033 total pledged

    init_growth: float = inputs["initial_growth_sleeve_cost"]
    cash_2027: float = inputs.get("cash_from_holdings", 0.0)
    cash_2028: float = inputs["start_of_2028_cash"]  # 150000

    results: Dict[str, List[float]] = {
        "cost_2028": [],
        "sleeve_2031": [],
        "floor_2033": [],
        "sleeve_2033": [],
        "contribution_2033": [],
        "flexibility_2033": [],
        "contribution_today": [],
    }

    for _ in range(trials):
        # 6 annual standard normal draws (2027..2032) + 1 yield shock draw for 2028
        z_years = [random.gauss(0.0, 1.0) for _ in range(6)]
        z_yield = random.gauss(0.0, 1.0)

        # Lognormal annual growth factors: EXP(mu + sigma * z)
        growth_factors = [math.exp(mu + sigma * z) for z in z_years]

        # Yield shock in Jan 2028 shifts cost to complete the ladder
        yield_change = 0.01 * z_yield
        cost_to_complete = base_ladder_2028_cost * math.exp(-7.5 * yield_change)

        # Jan 2027 -> Jan 2028
        sleeve = init_growth * growth_factors[0]
        net_2028_inflow = (cash_2027 + cash_2028) - cost_to_complete
        sleeve += net_2028_inflow

        # Jan 2028 -> Jan 2031 (3 years: 2028, 2029, 2030)
        for yr_idx in range(1, 4):
            sleeve *= growth_factors[yr_idx]
        sleeve_2031 = sleeve

        # Lock 1/3 floor at Jan 2031 into 2-yr Treasury at floor_yield
        locked_floor = sleeve_2031 * floor_share
        remaining_sleeve = sleeve_2031 * (1.0 - floor_share)

        # Jan 2031 -> Jan 2033 (2 years: 2031, 2032)
        floor_2033 = locked_floor * ((1.0 + floor_yield) ** 2)
        for yr_idx in range(4, 6):
            remaining_sleeve *= growth_factors[yr_idx]

        total_2033 = floor_2033 + remaining_sleeve
        contribution_2033 = total_2033 * contrib_share
        flexibility_2033 = total_2033 - contribution_2033
        contribution_today = contribution_2033 / ((1.0 + inflation) ** 6)

        results["cost_2028"].append(cost_to_complete)
        results["sleeve_2031"].append(sleeve_2031)
        results["floor_2033"].append(floor_2033)
        results["sleeve_2033"].append(remaining_sleeve)
        results["contribution_2033"].append(contribution_2033)
        results["flexibility_2033"].append(flexibility_2033)
        results["contribution_today"].append(contribution_today)

    return results


def summarize_results(results: Dict[str, List[float]]) -> None:
    pcts = [5, 10, 25, 50, 75, 90, 95]
    for metric, values in results.items():
        s = sorted(values)
        mean_val = sum(s) / len(s)
        stats = " | ".join(f"P{p}: ${percentile(s, p):,.0f}" for p in pcts)
        print(f"{metric:20s} -> Mean: ${mean_val:,.0f} | {stats}")