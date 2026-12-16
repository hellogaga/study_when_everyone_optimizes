"""Compare intraday trading strategies with the same household schedules."""

from dataclasses import replace

import numpy as np
import pandas as pd

from .audit import audit_curves, price_order_schedule
from .model import HOURS, household_profiles, settlement, sweep

COMPARISON_CORRECTION = 0.20


def optimization_summary(market, home, p):
    """Verify each LP against independent transfers and save daily household totals."""
    rows = []
    for day, block in home.groupby(home.index.date):
        prices = market.spot.loc[block.index].to_numpy()
        change = (block.optimized - block.original).to_numpy()
        flexible = p.daily_kwh * p.flex_share
        allocation = change + flexible / len(block)
        expected = price_order_schedule(prices, flexible, p.max_kw, p.max_shift_kwh)
        np.testing.assert_allclose(allocation, expected, atol=1e-9)
        np.testing.assert_allclose(block.sum(), p.daily_kwh, atol=1e-9)
        shifted = change.clip(min=0).sum()
        if shifted > p.max_shift_kwh + 1e-9:
            raise ValueError(f"Shift limit exceeded on {day}")
        costs = prices @ block.to_numpy() / 1000
        rows.append({
            "day": str(day),
            "intervals": len(block),
            "original_kwh": block.original.sum(),
            "optimized_kwh": block.optimized.sum(),
            "shifted_kwh": shifted,
            "peak_flexible_kw": allocation.max() / HOURS,
            "original_day_ahead_eur": costs[0],
            "optimized_day_ahead_eur": costs[1],
            "saving_day_ahead_eur": costs[0] - costs[1],
        })
    return pd.DataFrame(rows)


def hourly_profiles(market, home):
    """Summarise the replay for display only, after the quarter-hour optimisation."""
    prices = market[["spot", "vwap", "imbalance"]].rename(
        columns={
            "spot": "day_ahead_eur_mwh",
            "vwap": "intraday_vwap_eur_mwh",
            "imbalance": "imbalance_eur_mwh",
        }
    )
    household_kw = home.add_suffix("_kw") / HOURS
    hourly = prices.join(household_kw).resample("h").mean()
    return hourly.rename_axis("hour_start_local").reset_index()


def shift_sensitivity(market, home, p):
    """Full participation under the daily shift limits reported in the article."""
    rows = []
    for limit in sorted({0, 2, 4, 6, p.max_shift_kwh}):
        alt = replace(p, max_shift_kwh=limit)
        sample = home
        if limit != p.max_shift_kwh:
            sample = household_profiles(market, alt, solver=price_order_schedule)
        load = sample * p.households / 1000
        q = settlement(load, alt, 1)
        saving = 0.0 - market.vwap @ q.intraday - market.imbalance @ q.residual
        rows.append({"max_shift_kwh": limit, "saving_eur_mwh": saving / load.original.sum()})
    return pd.DataFrame(rows)


def daily_savings(market, load, p):
    """Full-participation savings for each day and the rest of the week."""
    q = settlement(load, p, 1)
    savings = -(market.vwap * q.intraday + market.imbalance * q.residual)
    daily = savings.groupby(market.index.date).sum()
    return pd.DataFrame({
        "day": daily.index,
        "correction": p.correction,
        "saving_eur": daily.values,
        "remaining_days_eur": daily.sum() - daily.values,
    })


def analyse(market, p):
    home = household_profiles(market, p)
    optimization = optimization_summary(market, home, p)
    load = home * p.households / 1000
    tables = {
        "optimization": optimization,
        "hourly": hourly_profiles(market, home),
        "sensitivity": shift_sensitivity(market, home, p),
    }
    audit = {}
    comparison = replace(p, correction=COMPARISON_CORRECTION)
    for name, case in (("curves", p), ("intraday_20", comparison)):
        tables[name] = sweep(market, load, case)
        audit[name] = audit_curves(market, case, tables[name])
    tables["daily"] = pd.concat(
        [daily_savings(market, load, case) for case in dict.fromkeys((p, comparison))],
        ignore_index=True,
    )
    return tables, audit
