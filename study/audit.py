"""Check the curves by recalculating individual interval trades at each share."""

import numpy as np


def price_order_schedule(prices, kwh, kw, max_shift_kwh):
    """Independently transfer energy from expensive to cheaper price blocks."""
    _, groups, counts = np.unique(prices, return_inverse=True, return_counts=True)
    energy = counts * (kwh / len(prices))
    capacity = counts * kw / 4
    low, high = 0, len(counts) - 1
    remaining = max_shift_kwh
    while low < high and remaining > 0:
        room = capacity[low] - energy[low]
        available = energy[high]
        moved = min(room, available, remaining)
        energy[low] += moved
        energy[high] -= moved
        remaining -= moved
        if moved == room:
            low += 1
        if moved == available:
            high -= 1
    return (energy / counts)[groups]


def audit_curves(market, p, curves):
    """Independent of linprog and sweep. Fixed loads cancel in all cost differences."""
    shifts = []
    for _, day in market.groupby(market.index.date):
        flexible = p.daily_kwh * p.flex_share
        allocation = price_order_schedule(day.spot.to_numpy(), flexible, p.max_kw, p.max_shift_kwh)
        shift = allocation - flexible / len(day)
        np.testing.assert_allclose(shift.sum(), 0, atol=1e-9)
        shifts.append(shift / 1000)  # MWh per customer, by interval
    shift = np.concatenate(shifts)
    spot = market.spot.to_numpy()
    intraday = market.vwap.to_numpy()
    imbalance = market.imbalance.to_numpy()
    saving = -np.sum(spot * shift)
    expected = []
    for pct in range(101):
        n = p.households * pct / 100
        moved = n * shift
        trade = moved * p.correction
        residual = moved - trade
        change = np.sum(intraday * trade + imbalance * residual)
        gap = change + n * saving
        charge = gap / p.households
        expected.append([n * (saving - charge), -(p.households - n) * charge, -change, gap])

    columns = ["optimizer_total_eur", "non_optimizer_total_eur", "combined_eur", "gap_eur"]
    np.testing.assert_array_equal(curves.penetration_pct, np.arange(101))
    actual = curves[columns].to_numpy()
    np.testing.assert_allclose(actual, expected, atol=1e-7, rtol=1e-11)
    return {
        "rows_verified": len(curves),
        "max_absolute_error_eur": float(np.max(np.abs(actual - expected))),
        "verified_columns": columns,
    }
