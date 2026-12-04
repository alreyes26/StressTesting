import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_inputs():
    with open(DATA_DIR / "inputs.json", encoding="utf-8") as f:
        return json.load(f)


def curve_yield(years, curve):
    # Straight line between the 5, 7, 10 and 20 year par yields (same as Ladder!D)
    points = [(5, curve["5y"]), (7, curve["7y"]), (10, curve["10y"]), (20, curve["20y"])]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if years <= x1:
            return y0 + (y1 - y0) * (years - x0) / (x1 - x0)
    return points[-1][1]


def rung_yield(rung, inputs):
    y = curve_yield(rung["years"], inputs["treasury_yields_nov_10_2026"])
    # only the iBonds funds charge the 0.07% fee, the bonds we hold directly don't
    if rung["is_fund"]:
        y -= inputs["rates_and_fees"]["fund_fee"]
    return y


def stress_value(years, y, payout, stress_rate):
    # Buy the rung fully at yield y, but every coupon only earns stress_rate after that.
    # Cost today is payout / (1+y)^n, and that money grows to cost * (1 + y * annuity factor).
    annuity = ((1 + stress_rate) ** years - 1) / stress_rate
    return payout * (1 + y * annuity) / (1 + y) ** years


def build_ladder(inputs, yield_change=0.0):
    payout = inputs["cash_flows"]["annual_payout"]
    stress_rate = inputs["rates_and_fees"]["stress_reinvestment_rate"]

    rows = []
    for rung in inputs["rungs"]:
        n = rung["years"]
        y = rung_yield(rung, inputs)
        value = rung["cost"] * (1 + y) ** n
        still_needed = max(0.0, payout - value)
        stressed = stress_value(n, y, payout, stress_rate)

        rows.append({
            "payment_year": rung["payment_year"],
            "holding": rung["holding"],
            "years": n,
            "yield": y,
            "full_cost_2027": payout / (1 + y) ** n,
            "bought_2027": rung["cost"],
            "value_at_payment": value,
            "funded_pct": value / payout,
            "still_needed": still_needed,
            # one year later the rung is n-1 years out, and yields may have moved
            "cost_2028": still_needed / (1 + y + yield_change) ** (n - 1),
            "stress_value": stressed,
            "stress_shortfall": payout - stressed,
        })
    return rows


def completion_cost_2028(ladder, yield_change):
    # what it costs in Jan 2028 to top every rung up to $50k if yields moved by yield_change
    return sum(r["still_needed"] / (1 + r["yield"] + yield_change) ** (r["years"] - 1) for r in ladder)


def reserve_value(payout, rate, payments_left=10):
    # value in January of the payments still owed, counting this January's payment (annuity due)
    return payout * (1 - (1 + rate) ** -payments_left) / rate * (1 + rate)


def ladder_totals(rows, inputs):
    payout = inputs["cash_flows"]["annual_payout"]
    owed = payout * len(rows)
    total = lambda key: sum(r[key] for r in rows)
    return {
        "full_cost_2027": total("full_cost_2027"),
        "bought_2027": total("bought_2027"),
        "value_at_payment": total("value_at_payment"),
        "funded_share": total("value_at_payment") / owed,
        "still_needed": total("still_needed"),
        "cost_2028": total("cost_2028"),
        "stress_value": total("stress_value"),
        "stress_shortfall": total("stress_shortfall"),
        "stress_funded_ratio": total("stress_value") / owed,
    }


if __name__ == "__main__":
    inputs = load_inputs()
    rows = build_ladder(inputs)

    print(f"{'Year':<6}{'Holding':<20}{'Yield':>8}{'Funded':>9}{'Cost 2028':>12}{'Stress short':>14}")
    for r in rows:
        print(f"{r['payment_year']:<6}{r['holding']:<20}{r['yield']:>8.3%}{r['funded_pct']:>9.1%}"
              f"{r['cost_2028']:>12,.0f}{r['stress_shortfall']:>14,.0f}")

    t = ladder_totals(rows, inputs)
    payout = inputs["cash_flows"]["annual_payout"]
    rates = inputs["rates_and_fees"]
    print()
    print(f"Cost to fully fund, Jan 2027:   ${t['full_cost_2027']:,.0f}")
    print(f"Share funded by first $300k:    {t['funded_share']:.1%}  (value on payment dates ${t['value_at_payment']:,.0f})")
    print(f"Cost to complete, Jan 2028:     ${t['cost_2028']:,.0f}")
    print(f"Stress at 2% reinvestment:      ${t['stress_shortfall']:,.0f} short, {t['stress_funded_ratio']:.1%} funded")
    for key in ("reserve_rate_low", "reserve_rate_base", "reserve_rate_high"):
        print(f"Reserve Jan 2033 at {rates[key]:.1%}:      ${reserve_value(payout, rates[key]):,.0f}")
