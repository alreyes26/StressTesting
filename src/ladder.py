import numpy as np


def interpolate_net_yields(
    years: np.ndarray,
    y5: float,
    y7: float,
    y10: float,
    y20: float,
    fund_fee: float,
    fee_max_years: float = 10.0,
) -> np.ndarray:
    """Interpolate Treasury yields across maturities and apply fee up to fee_max_years."""
    t = np.asarray(years, dtype=float)
    knots_x = np.array([5.0, 7.0, 10.0, 20.0], dtype=float)
    knots_y = np.array([y5, y7, y10, y20], dtype=float)

    gross_yields = np.interp(t, knots_x, knots_y)
    fee_mask = t <= fee_max_years
    return np.where(fee_mask, gross_yields - fund_fee, gross_yields)


def ladder_summary(
    years: np.ndarray,
    rung_yields: np.ndarray,
    rung_costs_2027: np.ndarray,
    annual_payout: float = 50_000.0,
) -> dict[str, np.ndarray]:
    """Compute maturity values, funded ratios, shortfalls, and Jan 2028 completion costs."""
    y = np.asarray(rung_yields, dtype=float)
    t = np.asarray(years, dtype=float)
    c = np.asarray(rung_costs_2027, dtype=float)

    maturity_val = c * ((1.0 + y) ** t)
    funded_pct = maturity_val / annual_payout
    still_needed = np.maximum(0.0, annual_payout - maturity_val)
    cost_2028_per_rung = still_needed / ((1.0 + y) ** (t - 1.0))

    return {
        "maturity_val": maturity_val,
        "funded_pct": funded_pct,
        "still_needed": still_needed,
        "cost_2028_per_rung": cost_2028_per_rung,
        "total_cost_2028": np.sum(cost_2028_per_rung, axis=-1),
    }


def ladder_completion_cost_2028(
    years: np.ndarray,
    rung_yields: np.ndarray,
    rung_costs_2027: np.ndarray,
    annual_payout: float = 50_000.0,
) -> np.ndarray:
    """Return total Jan 2028 dollar cost required to bring all rungs up to annual_payout."""
    return ladder_summary(years, rung_yields, rung_costs_2027, annual_payout)["total_cost_2028"]