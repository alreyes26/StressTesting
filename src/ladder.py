import json
import math
from typing import Dict, List


ANNUAL_PAYOUT: float = 50_000.0

PAYMENT_YEARS: List[int] = [2033, 2034, 2035, 2036, 2037, 2038, 2039, 2040, 2041, 2042]
RUNG_HOLDINGS: List[str] = [
    "IBTM",
    "IBTO",
    "IBTP",
    "IBTQ",
    "IBTR",
    "B-T-4.750-15022037",
    "B-T-4.500-15052038",
    "B-T-4.375-15112039",
    "B-T-4.250-15112040",
    "B-T-3.125-15112041",
]
YEARS_FROM_2027: List[int] = [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
YIELD_ASSUMED: List[float] = [
    0.0478,
    0.0482,
    0.0485,
    0.0488,
    0.0491,
    0.0502,
    0.0506,
    0.0510,
    0.0514,
    0.0519,
]
BOUGHT_2027: List[float] = [
    23394.0,
    19990.0,
    20483.0,
    19787.0,
    19312.0,
    18551.0,
    17078.0,
    16564.0,
    16174.0,
    15407.0,
]


def interpolate_net_yields(
    years: List[int],
    y5: float = 0.0481,
    y7: float = 0.0489,
    y10: float = 0.0498,
    y20: float = 0.0539,
    fund_fee: float = 0.0007,
    fee_max_years: int = 10,
) -> List[float]:
    """Interpolate Treasury yields across maturities and subtract fund fee up to fee_max_years."""
    knots_x = [5.0, 7.0, 10.0, 20.0]
    knots_y = [y5, y7, y10, y20]
    net_yields: List[float] = []

    for yr in years:
        t = float(yr)
        if t <= knots_x[0]:
            gross = knots_y[0]
        elif t >= knots_x[-1]:
            gross = knots_y[-1]
        else:
            gross = knots_y[-1]
            for idx in range(len(knots_x) - 1):
                x0, x1 = knots_x[idx], knots_x[idx + 1]
                if x0 <= t <= x1:
                    y0, y1 = knots_y[idx], knots_y[idx + 1]
                    gross = y0 + (y1 - y0) * ((t - x0) / (x1 - x0))
                    break

        fee = fund_fee if yr <= fee_max_years else 0.0
        net_yields.append(gross - fee)

    return net_yields


def stress_reinvestment_value(years_from_2027: int, yield_rate: float, stress_rate: float = 0.02, payout: float = ANNUAL_PAYOUT) -> float:
    """Par-bond approximation: annual coupon = yield * payout reinvested at stress_rate."""
    annual_coupon = yield_rate * payout
    if stress_rate == 0.0:
        reinvested_coupons = annual_coupon * years_from_2027
    else:
        reinvested_coupons = annual_coupon * (((1.0 + stress_rate) ** years_from_2027 - 1.0) / stress_rate)
    return payout - annual_coupon + reinvested_coupons


def build_ladder_table(
    years: List[int] = YEARS_FROM_2027,
    yields: List[float] = YIELD_ASSUMED,
    bought_2027: List[float] = BOUGHT_2027,
    annual_payout: float = ANNUAL_PAYOUT,
    stress_rate: float = 0.02,
) -> List[Dict[str, float]]:
    """Compute per-rung ladder metrics matching the spreadsheet."""
    rows: List[Dict[str, float]] = []

    for i in range(len(years)):
        yr = years[i]
        y = yields[i]
        c_2027 = bought_2027[i]

        full_cost_2027 = annual_payout / ((1.0 + y) ** yr)
        value_at_payment = c_2027 * ((1.0 + y) ** yr)
        funded_pct = value_at_payment / annual_payout
        still_needed = max(0.0, annual_payout - value_at_payment)
        cost_2028 = still_needed / ((1.0 + y) ** (yr - 1))

        stress_val = stress_reinvestment_value(yr, y, stress_rate=stress_rate, payout=annual_payout)
        stress_shortfall = max(0.0, annual_payout - stress_val)

        rows.append({
            "payment_year": float(PAYMENT_YEARS[i]),
            "years_from_2027": float(yr),
            "yield": y,
            "full_cost_2027": full_cost_2027,
            "bought_2027": c_2027,
            "value_at_payment": value_at_payment,
            "funded_pct": funded_pct,
            "still_needed": still_needed,
            "cost_2028": cost_2028,
            "stress_value": stress_val,
            "stress_shortfall": stress_shortfall,
        })

    return rows


def ladder_totals(rows: List[Dict[str, float]], annual_payout: float = ANNUAL_PAYOUT) -> Dict[str, float]:
    """Aggregate totals and headline ladder metrics."""
    full_cost_2027 = sum(r["full_cost_2027"] for r in rows)
    bought_2027 = sum(r["bought_2027"] for r in rows)
    value_at_payment = sum(r["value_at_payment"] for r in rows)
    still_needed = sum(r["still_needed"] for r in rows)
    cost_2028 = sum(r["cost_2028"] for r in rows)
    stress_value = sum(r["stress_value"] for r in rows)
    stress_shortfall = sum(r["stress_shortfall"] for r in rows)

    total_owed = annual_payout * len(rows)
    return {
        "full_cost_2027": full_cost_2027,
        "bought_2027": bought_2027,
        "ladder_share_2027": bought_2027 / full_cost_2027,
        "value_at_payment": value_at_payment,
        "still_needed": still_needed,
        "cost_2028": cost_2028,
        "stress_value": stress_value,
        "stress_shortfall": stress_shortfall,
        "stress_funded_ratio": stress_value / total_owed,
    }


def ladder_completion_cost_2028(
    years: List[int],
    rung_yields: List[float],
    rung_costs_2027: List[float],
    annual_payout: float = ANNUAL_PAYOUT,
) -> float:
    """Return total Jan 2028 cost to complete the ladder."""
    total = 0.0
    for i in range(len(years)):
        yr = years[i]
        y = rung_yields[i]
        c = rung_costs_2027[i]
        maturity_val = c * ((1.0 + y) ** yr)
        still_needed = max(0.0, annual_payout - maturity_val)
        total += still_needed / ((1.0 + y) ** (yr - 1))
    return total


if __name__ == "__main__":
    ladder_rows = build_ladder_table()
    totals = ladder_totals(ladder_rows)
    print(json.dumps(totals, indent=2))