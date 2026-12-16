"""Quantities in MWh per interval, prices in EUR/MWh and costs in EUR."""

import tomllib
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

ZONE = "Europe/Stockholm"
HOURS = 0.25
FIELDS = {
    "spot_price_eur_mwh": "spot",
    "intraday_vwap_eur_mwh": "vwap",
    "imbalance_price_eur_mwh": "imbalance",
}


@dataclass(frozen=True)
class Portfolio:
    households: int
    daily_kwh: float
    flex_share: float
    max_kw: float
    correction: float
    max_shift_kwh: float

    def __post_init__(self):
        if not isinstance(self.households, int) or self.households < 1:
            raise ValueError("Expected a positive household count")
        for value in (self.daily_kwh, self.max_kw):
            if not np.isfinite(value) or value <= 0:
                raise ValueError("Energy and power must be positive and finite")
        if not np.isfinite(self.max_shift_kwh) or self.max_shift_kwh < 0:
            raise ValueError("Daily shift limit must be finite and non-negative")
        for share in (self.flex_share, self.correction):
            if not 0 <= share <= 1:
                raise ValueError("Ratios must lie in [0, 1]")


def settings(path="study.toml"):
    with Path(path).open("rb") as f:
        return Portfolio(**tomllib.load(f))


def read_market(path):
    raw = pd.read_csv(path, usecols=["timestamp_utc", "timestamp_local", "area", *FIELDS])
    if raw.empty:
        raise ValueError("The CSV has no observations. Fill a local copy of the template with SE4 data.")
    if not raw.area.eq("SE4").all():
        raise ValueError("Expected SE4 observations")
    utc = [datetime.fromisoformat(x) for x in raw.timestamp_utc]
    if any(x.utcoffset() != pd.Timedelta(0) for x in utc):
        raise ValueError("Expected explicit UTC timestamps")
    local = pd.DatetimeIndex(utc).tz_convert(ZONE)
    for reported, expected in zip(raw.timestamp_local, local):
        if datetime.fromisoformat(reported).isoformat() != expected.isoformat():
            raise ValueError(f"Inconsistent local timestamp at {reported}")
    start = local.min().normalize()
    end = local.max().normalize() + pd.DateOffset(days=1)
    expected = pd.date_range(start, end, freq="15min", inclusive="left")
    if not local.equals(expected) or end > pd.Timestamp.now(tz=ZONE):
        raise ValueError("Supply ordered, completed local days without gaps or duplicates")
    market = raw[list(FIELDS)].rename(columns=FIELDS).astype(float)
    if not np.isfinite(market.values).all():
        raise ValueError("Expected finite market prices")
    market.index = local
    return market


def schedule(prices, kwh, kw, max_shift_kwh):
    """Solve one household's daily LP. Return flexible kWh by quarter-hour."""
    n = len(prices)
    cap = HOURS * kw
    if not 0 <= kwh <= n * cap or max_shift_kwh < 0:
        raise ValueError("Infeasible daily flexible energy")
    base = kwh / n
    # x is flexible consumption and z bounds its increase from the original
    # schedule. Energy conservation makes sum of increases equal sum of cuts.
    eye = np.eye(n)
    result = linprog(
        np.r_[prices, np.zeros(n)],
        A_ub=np.block([[eye, -eye], [np.zeros((1, n)), np.ones((1, n))]]),
        b_ub=np.r_[np.full(n, base), max_shift_kwh],
        A_eq=np.r_[np.ones(n), np.zeros(n)][None, :],
        b_eq=[kwh],
        bounds=[(0, cap)] * n + [(0, None)] * n,
        method="highs",
    )
    if not result.success:
        raise ValueError(result.message)
    # Averaging equal-price decisions preserves cost and can only reduce shifts.
    _, groups, counts = np.unique(prices, return_inverse=True, return_counts=True)
    return (np.bincount(groups, weights=result.x[:n]) / counts)[groups]


def household_profiles(market, p, solver=schedule):
    """Generate the baseline and optimise one home in kWh per interval."""
    days = []
    for _, day in market.groupby(market.index.date):
        h = day.index.hour.to_numpy() + day.index.minute.to_numpy() / 60
        shape = 1 + np.exp(-0.5 * ((h - 7) / 1.5) ** 2) + 1.5 * np.exp(-0.5 * ((h - 18) / 2) ** 2)
        flex = p.daily_kwh * p.flex_share
        fixed = (p.daily_kwh - flex) * shape / shape.sum()
        optimal = solver(day.spot.to_numpy(), flex, p.max_kw, p.max_shift_kwh)
        days.append(
            pd.DataFrame(
                {
                    "original": fixed + flex / len(day),
                    "optimized": fixed + optimal,
                },
                index=day.index,
            )
        )
    return pd.concat(days)


def profiles(market, p):
    """Portfolio MWh at zero and complete adoption."""
    return household_profiles(market, p) * p.households / 1000


def settlement(load, p, theta):
    if not 0 <= theta <= 1:
        raise ValueError("Penetration must lie in [0, 1]")
    change = theta * (load.optimized - load.original)
    demand = load.original + change
    da = load.original
    intraday = p.correction * (demand - da)
    return pd.DataFrame(
        {"demand": demand, "da": da, "intraday": intraday, "residual": demand - da - intraday}
    )


def sweep(market, load, p):
    """Scale signed trades at fixed prices, sharing the full gap across all kWh."""
    q = settlement(load, p, 1)
    pct = np.arange(101)
    share = pct / 100
    baseline = market.spot @ load.original
    energy = load.original.sum()
    saving_per_mwh = (baseline - market.spot @ load.optimized) / energy
    intraday = share * (market.vwap @ q.intraday)
    imbalance = share * (market.imbalance @ q.residual)
    cost = baseline + intraday + imbalance
    gap = cost - (baseline - share * saving_per_mwh * energy)
    rate = gap / energy
    optimizer_saving = saving_per_mwh - rate

    # Group totals also reconcile the bills with the independent interval audit.
    optimizer_total = share * energy * optimizer_saving
    non_optimizer_total = -(1 - share) * energy * rate + 0.0
    np.testing.assert_allclose(optimizer_total + non_optimizer_total, baseline - cost, atol=1e-8)
    return pd.DataFrame({
        "penetration_pct": pct,
        "optimizer_total_eur": optimizer_total,
        "non_optimizer_total_eur": non_optimizer_total,
        "combined_eur": baseline - cost,
        "gap_eur": gap,
        "additional_cost_eur_mwh": rate,
        "additional_cost_per_household_eur": rate * energy / p.households,
        "optimizer_bill_eur": np.where(share > 0, (baseline - energy * optimizer_saving) / p.households, np.nan),
        "non_optimizer_bill_eur": np.where(share < 1, (baseline + energy * rate) / p.households, np.nan),
        "day_ahead_eur": baseline,
        "intraday_eur": intraday,
        "imbalance_eur": imbalance,
        "procurement_eur": cost,
    })
