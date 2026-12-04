import math
import random

from ladder import BOUGHT_2027, YEARS_FROM_2027, YIELD_ASSUMED, ladder_completion_cost_2028


def percentile(sorted_values, p):

    pos = (p / 100.0) * (len(sorted_values) - 1)
    low = math.floor(pos)
    high = math.ceil(pos)
    if low == high:
        return sorted_values[low]
    frac = pos - low
    return sorted_values[low] * (1.0 - frac) + sorted_values[high] * frac


def simulate_paths(trials=2000, seed=42,
                   init_growth_2027=103885.34,
                   log_mu=0.0732921479998012,       # Assumptions!B60
                   log_sigma=0.135155941160684,     # Assumptions!B59
                   cash_2028_plus_2027_leftover=150000.0 + 9099.71152 * 1.043,  # $150k + 2027 cash at the T-bill rate
                   yield_vol_2028=0.01,
                   floor_share=1.0 / 3.0,
                   floor_yield=0.04,
                   contrib_share_of_growth_2033=0.50,
                   inflation=0.03):
    rng = random.Random(seed)
    keys = ["cost_2028", "growth_2028", "growth_2031", "floor_2033", "growth_2033",
            "contribution_2033", "flexibility_2033", "contribution_today"]
    out = {k: [] for k in keys}

    for _ in range(trials):

        z_years = [rng.gauss(0.0, 1.0) for _ in range(6)]
        z_yield = rng.gauss(0.0, 1.0)

        factors = [math.exp(log_mu + log_sigma * z) for z in z_years]
        yield_change = yield_vol_2028 * z_yield

        cost_2028 = ladder_completion_cost_2028(YEARS_FROM_2027, YIELD_ASSUMED, BOUGHT_2027,
                                                yield_change=yield_change)

        # 2027 -> 2028, then whatever's left of the new money goes into growth
        growth_2028 = init_growth_2027 * factors[0] + (cash_2028_plus_2027_leftover - cost_2028)
        # 2028, 2029, 2030
        growth_2031 = growth_2028 * factors[1] * factors[2] * factors[3]

        # Jan 2031: lock the floor in short Treasuries, rest stays invested 2 more years
        floor_2033 = (growth_2031 * floor_share) * ((1.0 + floor_yield) ** 2)
        growth_2033 = (growth_2031 * (1.0 - floor_share)) * factors[4] * factors[5]

        contrib = floor_2033 + contrib_share_of_growth_2033 * growth_2033

        out["cost_2028"].append(cost_2028)
        out["growth_2028"].append(growth_2028)
        out["growth_2031"].append(growth_2031)
        out["floor_2033"].append(floor_2033)
        out["growth_2033"].append(growth_2033)
        out["contribution_2033"].append(contrib)
        out["flexibility_2033"].append(growth_2033 * (1.0 - contrib_share_of_growth_2033))
        out["contribution_today"].append(contrib / ((1.0 + inflation) ** 6))

    return out


def print_summary(sim):
    pcts = [5, 10, 25, 50, 75, 90, 95]
    for key, vals in sim.items():
        s = sorted(vals)
        avg = sum(s) / len(s)
        row = " | ".join(f"P{p}: ${percentile(s, p):,.0f}" for p in pcts)
        print(f"{key:20s} | Avg: ${avg:,.0f} | {row}")


if __name__ == "__main__":
    print_summary(simulate_paths())
