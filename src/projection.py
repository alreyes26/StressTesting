import math

from ladder import build_ladder, ladder_totals, load_inputs, reserve_value


def sleeve_stats(inputs):
    g = inputs["growth_sleeve"]
    w, r, vol, corr = g["weights"], g["expected_returns"], g["volatilities"], g["correlations"]

    expected = sum(wi * ri for wi, ri in zip(w, r))
    variance = sum(w[i] * w[j] * vol[i] * vol[j] * corr[i][j] for i in range(3) for j in range(3))
    sd = math.sqrt(variance)

    # a typical path earns less than the average return because of volatility
    compound = math.sqrt((1 + expected) ** 2 - sd ** 2) - 1

    # lognormal parameters for the simulation (Assumptions!B59 and B60)
    sigma = math.sqrt(math.log(1 + sd ** 2 / (1 + expected) ** 2))
    mu = math.log(1 + expected) - sigma ** 2 / 2

    return {"expected": expected, "volatility": sd, "compound": compound, "mu": mu, "sigma": sigma}


def money_for_growth_2028(inputs, completion_cost):
    # $150k plus last year's cash (earning the T-bill rate), minus whatever finishes the ladder
    h = inputs["holdings_2027"]
    cash = h["cash"] + h["accrued_interest"]
    return (inputs["cash_flows"]["contribution_2028"]
            + cash * (1 + inputs["rates_and_fees"]["tbill_rate"])
            - completion_cost)


def run_projection(inputs):
    g = inputs["growth_sleeve"]
    rates = inputs["rates_and_fees"]
    floor_share = g["default_floor_share"]
    give_share = g["contribution_share"]
    r = sleeve_stats(inputs)["compound"]

    completion = ladder_totals(build_ladder(inputs), inputs)["cost_2028"]
    new_money = money_for_growth_2028(inputs, completion)

    sleeve_2028 = inputs["holdings_2027"]["growth_sleeve_cost"] * (1 + r) + new_money
    sleeve_2031 = sleeve_2028 * (1 + r) ** 3

    floor_2031 = sleeve_2031 * floor_share
    floor_2033 = floor_2031 * (1 + rates["floor_rate"]) ** 2
    still_invested = sleeve_2031 - floor_2031

    reserve = reserve_value(inputs["cash_flows"]["annual_payout"], rates["reserve_rate_base"])

    two_year_returns = {
        "weak": g["stress_returns_2yr"]["weak"],
        "typical": (1 + r) ** 2 - 1,
        "strong": g["stress_returns_2yr"]["strong"],
    }

    results = {}
    for case, ret in two_year_returns.items():
        sleeve_2033 = still_invested * (1 + ret)
        contribution = floor_2033 + give_share * sleeve_2033
        results[case] = {
            "new_money_2028": new_money,
            "sleeve_2028": sleeve_2028,
            "sleeve_2031": sleeve_2031,
            "floor_2033": floor_2033,
            "sleeve_2033": sleeve_2033,
            "contribution": contribution,
            "kept_invested": (1 - give_share) * sleeve_2033,
            "contribution_2027_dollars": contribution / (1 + rates["inflation"]) ** 6,
            "contribution_twd": contribution * rates["usd_to_twd"],
            "total_2033": reserve + floor_2033 + sleeve_2033,
            "share_outside_reserve": contribution / (floor_2033 + sleeve_2033),
        }
    return results


if __name__ == "__main__":
    inputs = load_inputs()
    s = sleeve_stats(inputs)
    print(f"Sleeve: expected {s['expected']:.2%}, volatility {s['volatility']:.2%}, compound {s['compound']:.2%}")
    print()

    results = run_projection(inputs)
    labels = list(results["typical"].keys())
    print(f"{'':<28}" + "".join(f"{c:>14}" for c in results))
    for label in labels:
        row = "".join(f"{results[c][label]:>14,.0f}" if label != "share_outside_reserve"
                      else f"{results[c][label]:>14.1%}" for c in results)
        print(f"{label:<28}{row}")
