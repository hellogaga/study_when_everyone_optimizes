from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from study.__main__ import simulate
from study import model
from study.audit import audit_curves, price_order_schedule
from study.experiments import hourly_profiles
from study.figures import read_results
from study.model import (
    HOURS,
    ZONE,
    Portfolio,
    household_profiles,
    profiles,
    read_market,
    schedule,
    settlement,
    sweep,
)

SAMPLE = Path(__file__).resolve().parents[1] / "market_data_SE4.csv"
if not SAMPLE.is_file():
    pytest.skip("Local SE4 input required for replay tests", allow_module_level=True)
REFERENCE, SAVED = read_results(SAMPLE.parent / "results")
if sha256(SAMPLE.read_bytes()).hexdigest() != REFERENCE["input_sha256"]:
    pytest.skip("Replay tests require the article's reference input", allow_module_level=True)

P = Portfolio(
    households=1000,
    daily_kwh=20,
    flex_share=0.3,
    max_kw=3,
    max_shift_kwh=4,
    correction=0.8,
)
MARKET = read_market(SAMPLE)
LOAD = profiles(MARKET, P)


def test_hourly_profiles_match_market_and_single_household():
    hourly = hourly_profiles(MARKET, LOAD * 1000 / P.households)
    starts = pd.to_datetime(hourly.hour_start_local, utc=True)
    np.testing.assert_array_equal(starts.to_numpy(), MARKET.index[::4].tz_convert("UTC").to_numpy())
    prices = MARKET[["spot", "vwap", "imbalance"]].to_numpy().reshape(-1, 4, 3)
    np.testing.assert_allclose(
        hourly[["day_ahead_eur_mwh", "intraday_vwap_eur_mwh", "imbalance_eur_mwh"]],
        prices.mean(axis=1),
    )
    one = profiles(MARKET, replace(P, households=1))
    np.testing.assert_allclose(one * P.households, LOAD)
    # One hour of consumption in kWh has the same numerical value as its mean kW.
    kwh = one.to_numpy().reshape(-1, 4, 2).sum(axis=1) * 1000
    np.testing.assert_allclose(hourly[["original_kw", "optimized_kw"]], kwh)
    flex_kw = (one.optimized - one.original) * 1000 / HOURS + 0.25
    np.testing.assert_allclose(flex_kw.groupby(one.index.date).max(), P.max_kw)
    moved = (one.optimized - one.original).clip(lower=0) * 1000
    np.testing.assert_allclose(moved.groupby(one.index.date).sum(), P.max_shift_kwh)


def test_schedule_uses_cheapest_intervals_and_splits_ties():
    x = schedule(np.array([1.0, -3.0, 1.0, 8.0]), 1.25, 3, 1.25)
    np.testing.assert_allclose(x, [0.25, 0.75, 0.25, 0])
    with pytest.raises(ValueError, match="Infeasible"):
        schedule(np.ones(96), 25, 1, 4)


def test_shift_limit_counts_energy_once_and_allows_no_change():
    prices = np.array([4, 1, 3, 2])
    np.testing.assert_allclose(schedule(prices, 1, 3, 0.125), [0.125, 0.375, 0.25, 0.25])
    np.testing.assert_allclose(schedule(prices, 1, 3, 0), 0.25)
    np.testing.assert_allclose(schedule(np.ones(4), 1, 3, 1), 0.25)
    with pytest.raises(ValueError, match="shift limit"):
        replace(P, max_shift_kwh=-1)


@pytest.mark.parametrize("share,limit", [(0.1, 4), (0.5, 4), (0.3, 0), (0.3, 2), (0.3, 6)])
def test_alternative_household_constraints_match_lp(share, limit):
    p = replace(P, flex_share=share, max_shift_kwh=limit)
    direct = household_profiles(MARKET, p, solver=price_order_schedule)
    pd.testing.assert_frame_equal(household_profiles(MARKET, p), direct, atol=1e-9)


@pytest.mark.parametrize("theta", [0, 0.37, 1])
@pytest.mark.parametrize("correction", [0.8, 0.2])
def test_energy_power_and_settlement(theta, correction):
    q = settlement(LOAD, replace(P, correction=correction), theta)
    mismatch = q.demand - q.da
    np.testing.assert_allclose(q.intraday, correction * mismatch, atol=1e-12)
    np.testing.assert_allclose(q.residual, (1 - correction) * mismatch, atol=1e-12)
    np.testing.assert_allclose(q.da + q.intraday + q.residual, q.demand)
    np.testing.assert_allclose(q.demand.groupby(q.index.date).sum(), 20)
    flex = (LOAD.optimized - LOAD.original) * 1000 / P.households + 6 / 96
    assert flex.min() >= -1e-10
    assert flex.max() <= P.max_kw * HOURS + 1e-10
    if theta > 0:
        assert q.intraday.min() < 0 < q.intraday.max()


@pytest.mark.parametrize("correction", [0.8, 0.2])
def test_signed_costs_and_bills(correction):
    p = replace(P, correction=correction)
    curves = sweep(MARKET, LOAD, p)
    energy = LOAD.original.sum()
    base = MARKET.spot @ LOAD.original
    theta = curves.penetration_pct / 100
    paid = p.households * (
        theta * curves.optimizer_bill_eur.fillna(0)
        + (1 - theta) * curves.non_optimizer_bill_eur.fillna(0)
    )
    np.testing.assert_allclose(paid, curves.procurement_eur, atol=1e-9)
    np.testing.assert_allclose(curves.combined_eur, base - paid, atol=1e-9)
    mixed = curves.query("0 < penetration_pct < 100")
    np.testing.assert_allclose(
        mixed.non_optimizer_bill_eur - mixed.optimizer_bill_eur,
        (base - MARKET.spot @ LOAD.optimized) / p.households,
    )
    np.testing.assert_allclose(curves.additional_cost_eur_mwh * energy, curves.gap_eur)
    np.testing.assert_allclose(curves.additional_cost_per_household_eur * p.households, curves.gap_eur)
    q = settlement(LOAD, p, 0.37)
    row = curves.set_index("penetration_pct").loc[37]
    assert row.intraday_eur == pytest.approx(MARKET.vwap @ q.intraday)
    assert row.day_ahead_eur == pytest.approx(MARKET.spot @ q.da)
    assert row.imbalance_eur == pytest.approx(MARKET.imbalance @ q.residual)
    assert row.gap_eur == pytest.approx(row.procurement_eur - MARKET.spot @ q.demand)


def test_empty_groups_have_no_average_and_zero_total():
    curves = sweep(MARKET, LOAD, P)
    for key, pct in [("optimizer", 0), ("non_optimizer", 100)]:
        absent = curves.penetration_pct == pct
        assert curves[f"{key}_bill_eur"].isna().equals(absent)
        assert curves.loc[absent, f"{key}_total_eur"].eq(0).all()
    full = curves.query("penetration_pct == 100")
    np.testing.assert_allclose(full.optimizer_total_eur, full.combined_eur)
    assert curves.loc[0, "combined_eur"] == 0


def test_no_flexibility():
    p = replace(P, flex_share=0)
    curves = sweep(MARKET, profiles(MARKET, p), p)
    np.testing.assert_allclose(curves.combined_eur, 0)


@pytest.mark.parametrize("issue", ["duplicate", "gap", "offset", "area", "missing", "infinite"])
def test_bad_input_rejected(tmp_path, issue):
    df = pd.read_csv(SAMPLE)
    if issue == "duplicate":
        df.iloc[4] = df.iloc[3]
    if issue == "gap":
        df = df.drop(20)
    if issue == "offset":
        df.loc[1, "timestamp_local"] = df.timestamp_utc[1]
    if issue == "area":
        df.loc[0, "area"] = "SE3"
    if issue == "missing":
        df.loc[1, "imbalance_price_eur_mwh"] = np.nan
    if issue == "infinite":
        df.loc[1, "intraday_vwap_eur_mwh"] = np.inf
    path = tmp_path / "market.csv"
    df.to_csv(path, index=False)
    with pytest.raises(ValueError):
        read_market(path)


@pytest.mark.parametrize("date,n", [("2025-03-30", 92), ("2025-10-26", 100)])
def test_clock_change(tmp_path, date, n):
    df = pd.read_csv(SAMPLE).iloc[:n].copy()
    local = pd.date_range(date, periods=n, freq="15min", tz=ZONE)
    df["timestamp_local"] = local
    df["timestamp_utc"] = local.tz_convert("UTC")
    path = tmp_path / "dst.csv"
    df.to_csv(path, index=False)
    market = read_market(path)
    load = profiles(market, P)
    np.testing.assert_allclose(load.sum(), [20, 20])
    hourly = hourly_profiles(market, load * 1000 / P.households)
    assert len(hourly) == n // 4
    assert hourly.hour_start_local.is_unique
    np.testing.assert_allclose(hourly[["original_kw", "optimized_kw"]].sum(), [20, 20])


def test_interval_audit_rejects_an_altered_row():
    curves = sweep(MARKET, LOAD, P)
    audit_curves(MARKET, P, curves)
    curves.loc[37, "optimizer_total_eur"] += 0.01
    with pytest.raises(AssertionError):
        audit_curves(MARKET, P, curves)


def test_simulation_matches_saved_results(tmp_path, monkeypatch):
    calls = []
    solve = model.linprog

    def tracked_solve(objective, **kwargs):
        calls.append(objective)
        return solve(objective, **kwargs)

    monkeypatch.setattr(model, "linprog", tracked_solve)
    simulate(SAMPLE, SAMPLE.parent / "study.toml", tmp_path)
    assert len(calls) == 7
    for objective, (_, day) in zip(calls, MARKET.groupby(MARKET.index.date)):
        np.testing.assert_array_equal(objective, np.r_[day.spot.to_numpy(), np.zeros(96)])
    meta, tables = read_results(tmp_path)
    assert meta["input_sha256"] == REFERENCE["input_sha256"]
    assert "hourly" in tables
    for name in SAVED:
        pd.testing.assert_frame_equal(tables[name], SAVED[name], atol=1e-8, rtol=1e-10)
    assert not list(tmp_path.glob("*.png"))
    assert not (tmp_path / "intervals.csv").exists()
