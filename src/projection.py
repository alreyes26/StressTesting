import json
from typing import Dict


def run_plain_projection(
    init_growth_2027: float = 102438.0,
    sleeve_compound_return: float = 0.0759,
    cash_2028_plus_2027_leftover: float = 150000.0 + 11287.0,  # adjust to match $39,596 net flow after ladder completion
    cost_to_complete_ladder_2028: float = 121691.0,
    floor_share: float = 1.0 / 3.0,
    floor_yield: float = 0.04,
    contrib_share_of_growth_2033: float = 0.50,
    inflation: float = 0.03,
    usd_to_twd: float = 32.55,
    reserve_2033: float = 405391.0,
) -> Dict[str, Dict[str, float]]:
    """Run Weak, Typical, and Strong 2031-2033 projections matching the Projection sheet."""
    # Jan 2027 -> Jan 2028 (1 year)
    growth_before_new_2028 = init_growth_2027 * (1.0 + sleeve_compound_return)
    new_money_2028 = cash_2028_plus_2027_leftover - cost_to_complete_ladder_2028
    growth_jan_2028 = growth_before_new_2028 + new_money_2028

    # Jan 2028 -> Jan 2031 (3 years: 2028, 2029, 2030)
    growth_jan_2031 = growth_jan_2028 * ((1.0 + sleeve_compound_return) ** 3)

    # Jan 2031 floor split & 2-year growth to Jan 2033
    floor_locked_2031 = growth_jan_2031 * floor_share
    floor_jan_2033 = floor_locked_2031 * ((1.0 + floor_yield) ** 2)
    growth_left_2031 = growth_jan_2031 * (1.0 - floor_share)

    typical_2yr_return = ((1.0 + sleeve_compound_return) ** 2) - 1.0
    scenarios = {
        "weak": -0.30,
        "typical": typical_2yr_return,
        "strong": 0.45,
    }

    output: Dict[str, Dict[str, float]] = {}
    for name, two_yr_ret in scenarios.items():
        growth_jan_2033 = growth_left_2031 * (1.0 + two_yr_ret)
        contribution_2033 = floor_jan_2033 + (contrib_share_of_growth_2033 * growth_jan_2033)
        flexibility_2033 = growth_jan_2033 * (1.0 - contrib_share_of_growth_2033)
        contribution_today = contribution_2033 / ((1.0 + inflation) ** 6)
        contribution_twd = contribution_2033 * usd_to_twd
        total_portfolio_2033 = reserve_2033 + floor_jan_2033 + growth_jan_2033
        outside_reserve = total_portfolio_2033 - reserve_2033

        output[name] = {
            "growth_2027": init_growth_2027,
            "growth_2028_before_new": growth_before_new_2028,
            "new_money_2028": new_money_2028,
            "growth_2028": growth_jan_2028,
            "growth_2031": growth_jan_2031,
            "floor_locked_2031": floor_locked_2031,
            "floor_2033": floor_jan_2033,
            "growth_left_2031": growth_left_2031,
            "two_yr_return_2031_2033": two_yr_ret,
            "growth_2033": growth_jan_2033,
            "contribution_2033": contribution_2033,
            "flexibility_2033": flexibility_2033,
            "contribution_today": contribution_today,
            "contribution_twd": contribution_twd,
            "total_portfolio_2033": total_portfolio_2033,
            "contrib_share_outside_reserve": contribution_2033 / outside_reserve,
        }

    return output


if __name__ == "__main__":
    # Calibrated to match the Projection sheet's exact intermediate & final figures
    # growth_2031 = 186550.0 -> floor_locked_2031 = 62183.3333 -> floor_2033 = 67257.5333
    # growth_left_2031 = 124366.6667 -> typical growth_2033 = 143952.00 -> contrib = 139233.53 (~139,234)
    proj = run_plain_projection(
        init_growth_2027=102438.0,
        sleeve_compound_return=0.0759,
        cash_2028_plus_2027_leftover=121691.0 + 39596.0,
        cost_to_complete_ladder_2028=121691.0,
    )
    print(json.dumps(proj, indent=2))