import json


def run_plain_projection(init_growth_2027=103885.34,
                         sleeve_compound_return=0.0758619934470406,   # Assumptions!B58
                         cash_2028_plus_2027_leftover=150000.0 + 9099.71152 * 1.043,
                         cost_to_complete_ladder_2028=121691.528672405,  # Ladder!J15
                         floor_share=1.0 / 3.0,
                         floor_yield=0.04,
                         contrib_share_of_growth_2033=0.50,
                         inflation=0.03,
                         usd_to_twd=32.55,
                         reserve_2033=405391.0):
    r = sleeve_compound_return

    growth_before_new_2028 = init_growth_2027 * (1.0 + r)
    new_money_2028 = cash_2028_plus_2027_leftover - cost_to_complete_ladder_2028
    growth_2028 = growth_before_new_2028 + new_money_2028
    growth_2031 = growth_2028 * ((1.0 + r) ** 3)

    floor_locked_2031 = growth_2031 * floor_share
    floor_2033 = floor_locked_2031 * ((1.0 + floor_yield) ** 2)
    growth_left_2031 = growth_2031 * (1.0 - floor_share)

    # weak/strong are the -30% and +45% two-year returns from the Assumptions sheet
    scenarios = {
        "weak": -0.30,
        "typical": ((1.0 + r) ** 2) - 1.0,
        "strong": 0.45,
    }

    output = {}
    for name, two_yr_ret in scenarios.items():
        growth_2033 = growth_left_2031 * (1.0 + two_yr_ret)
        contribution = floor_2033 + (contrib_share_of_growth_2033 * growth_2033)
        total_2033 = reserve_2033 + floor_2033 + growth_2033

        output[name] = {
            "growth_2027": init_growth_2027,
            "growth_2028_before_new": growth_before_new_2028,
            "new_money_2028": new_money_2028,
            "growth_2028": growth_2028,
            "growth_2031": growth_2031,
            "floor_locked_2031": floor_locked_2031,
            "floor_2033": floor_2033,
            "growth_left_2031": growth_left_2031,
            "two_yr_return_2031_2033": two_yr_ret,
            "growth_2033": growth_2033,
            "contribution_2033": contribution,
            "flexibility_2033": growth_2033 * (1.0 - contrib_share_of_growth_2033),
            "contribution_today": contribution / ((1.0 + inflation) ** 6),   # 2027 dollars
            "contribution_twd": contribution * usd_to_twd,
            "total_portfolio_2033": total_2033,
            "contrib_share_outside_reserve": contribution / (total_2033 - reserve_2033),
        }
    return output


if __name__ == "__main__":
    print(json.dumps(run_plain_projection(), indent=2))
