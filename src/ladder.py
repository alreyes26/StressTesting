import json

ANNUAL_PAYOUT = 50_000.0

PAYMENT_YEARS = [2033, 2034, 2035, 2036, 2037, 2038, 2039, 2040, 2041, 2042]
RUNG_HOLDINGS = [
    "IBTM", "IBTO", "IBTP", "IBTQ", "IBTR",
    "B-T-4.750-15022037",
    "B-T-4.500-15052038",
    "B-T-4.375-15112039",
    "B-T-4.250-15112040",
    "B-T-3.125-15112041",
]
YEARS_FROM_2027 = [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]

# interpolated from the Nov 10 2026 curve, minus the 0.07% fee on the 5 iBonds funds
YIELD_ASSUMED = [0.0478, 0.0482, 0.0485, 0.0488, 0.0491,
                 0.05021, 0.05062, 0.05103, 0.05144, 0.05185]

# cost at price paid (quantity x price), no commission or accrued interest
BOUGHT_2027 = [23394.20, 19989.90, 20482.55, 19787.04, 19311.95,
               18551.01974, 17077.62726, 16564.3578, 16174.20348, 15407.1002]


def interpolate_net_yields(years, y5=0.0481, y7=0.0489, y10=0.0498, y20=0.0539,
                           fund_fee=0.0007, fee_max_years=10):
    # straight line between the 5/7/10/20 year yields.
    # rungs 10 years out or less are the iBonds funds, so they pay the fee
    xs = [5, 7, 10, 20]
    ys = [y5, y7, y10, y20]
    result = []
    for yr in years:
        if yr <= xs[0]:
            gross = ys[0]
        elif yr >= xs[-1]:
            gross = ys[-1]
        else:
            for i in range(len(xs) - 1):
                if xs[i] <= yr <= xs[i + 1]:
                    gross = ys[i] + (ys[i + 1] - ys[i]) * ((yr - xs[i]) / (xs[i + 1] - xs[i]))
                    break
        fee = fund_fee if yr <= fee_max_years else 0.0
        result.append(gross - fee)
    return result


def stress_reinvestment_value(years_from_2027, yield_rate, stress_rate=0.02, payout=ANNUAL_PAYOUT):
    # buy the full rung today, but say every coupon only earns stress_rate once it's paid.
    # what's left at the end = cost * (1 + y * annuity factor)
    cost_today = payout / ((1.0 + yield_rate) ** years_from_2027)
    annuity_factor = ((1.0 + stress_rate) ** years_from_2027 - 1.0) / stress_rate
    return cost_today * (1.0 + yield_rate * annuity_factor)


def build_ladder_table(years=YEARS_FROM_2027, yields=YIELD_ASSUMED, bought_2027=BOUGHT_2027,
                       annual_payout=ANNUAL_PAYOUT, stress_rate=0.02):
    rows = []
    for i, (yr, y, cost) in enumerate(zip(years, yields, bought_2027)):
        value_at_payment = cost * ((1.0 + y) ** yr)
        still_needed = max(0.0, annual_payout - value_at_payment)
        stress_val = stress_reinvestment_value(yr, y, stress_rate=stress_rate, payout=annual_payout)

        rows.append({
            "payment_year": float(PAYMENT_YEARS[i]),
            "years_from_2027": float(yr),
            "yield": y,
            "full_cost_2027": annual_payout / ((1.0 + y) ** yr),
            "bought_2027": cost,
            "value_at_payment": value_at_payment,
            "funded_pct": value_at_payment / annual_payout,
            "still_needed": still_needed,
            # a year later the rung is one year closer
            "cost_2028": still_needed / ((1.0 + y) ** (yr - 1)),
            "stress_value": stress_val,
            "stress_shortfall": max(0.0, annual_payout - stress_val),
        })
    return rows


def ladder_totals(rows, annual_payout=ANNUAL_PAYOUT):
    def total(key):
        return sum(r[key] for r in rows)

    total_owed = annual_payout * len(rows)
    return {
        "full_cost_2027": total("full_cost_2027"),
        "bought_2027": total("bought_2027"),
        # NOTE: this is $ invested / cost to fully fund (61.7%),
        # not the 62.0% in the report (value on payment dates / $500k)
        "ladder_share_2027": total("bought_2027") / total("full_cost_2027"),
        "value_at_payment": total("value_at_payment"),
        "still_needed": total("still_needed"),
        "cost_2028": total("cost_2028"),
        "stress_value": total("stress_value"),
        "stress_shortfall": total("stress_shortfall"),
        "stress_funded_ratio": total("stress_value") / total_owed,
    }


def ladder_completion_cost_2028(years, rung_yields, rung_costs_2027,
                                annual_payout=ANNUAL_PAYOUT, yield_change=0.0):
    # cost in Jan 2028 to top every rung up to $50k.
    # simulation.py passes in a different yield_change for each path
    total = 0.0
    for yr, y, cost in zip(years, rung_yields, rung_costs_2027):
        still_needed = max(0.0, annual_payout - cost * ((1.0 + y) ** yr))
        total += still_needed / ((1.0 + y + yield_change) ** (yr - 1))
    return total


if __name__ == "__main__":
    totals = ladder_totals(build_ladder_table())
    print(json.dumps(totals, indent=2))
