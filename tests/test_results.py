"""Run without the private market file, including in a clean GitHub checkout."""

import re
from hashlib import sha256
from pathlib import Path
from shutil import copytree, ignore_patterns

import numpy as np
import pandas as pd
import pytest

from study.figures import amount, household_data, read_results, render
from study.model import FIELDS, read_market

ROOT = Path(__file__).resolve().parents[1]
META, TABLES = read_results(ROOT / "results")
N = META["portfolio"]["households"]
CURVES = TABLES["curves"]


def test_market_template_has_only_the_required_header():
    template = ROOT / "market_data_SE4.example.csv"
    header = ",".join(["timestamp_utc", "timestamp_local", "area", *FIELDS])
    assert template.read_text(encoding="utf-8").splitlines() == [header]
    with pytest.raises(ValueError, match="no observations"):
        read_market(template)


def test_saved_run_matches_configuration_and_article():
    assert sha256((ROOT / "study.toml").read_bytes()).hexdigest() == META["config_sha256"]
    available = {p.name for p in (ROOT / "results").glob("*.csv")}
    assert set(META["files"]) == available | {"hourly.csv"}
    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    p = META["portfolio"]
    assert META["area"] == "SE4"
    assert (META["first_day"], META["last_day"]) == ("2026-12-08", "2026-12-14")
    assert "8–14 December 2026" in article
    assert f"all {META['intervals']} quarter-hours" in article
    assert f"{p['max_shift_kwh'] / p['daily_kwh']:.0%} of its daily consumption" in article
    flexible = p["daily_kwh"] * p["flex_share"]
    assert f"{p['daily_kwh'] - flexible:g} kWh of fixed demand" in article
    assert f"reschedule {flexible:g} kWh" in article
    assert f"steady {flexible / 24:g} kW" in article
    assert f"0 to {p['max_kw']:g} kW" in article
    assert f"{p['max_shift_kwh']:g} kWh out of each day’s {p['daily_kwh']:g} kWh" in article


def test_daily_optimisation_reconciles_with_weekly_bills_and_article():
    daily = TABLES["optimization"]
    p = META["portfolio"]
    assert len(daily) == daily.day.nunique() == 7
    assert daily.intervals.eq(96).all()
    np.testing.assert_allclose(daily.original_kwh, p["daily_kwh"])
    np.testing.assert_allclose(daily.optimized_kwh, p["daily_kwh"])
    np.testing.assert_allclose(daily.shifted_kwh, p["max_shift_kwh"])
    assert daily.peak_flexible_kw.max() <= p["max_kw"] + 1e-9
    assert daily.saving_day_ahead_eur.min() >= -1e-9
    np.testing.assert_allclose(
        daily.original_day_ahead_eur - daily.optimized_day_ahead_eur, daily.saving_day_ahead_eur
    )
    bills = household_data(CURVES, N)
    original = daily.original_day_ahead_eur.sum()
    savings = daily.saving_day_ahead_eur.sum()
    assert original == pytest.approx(bills.loc[0, "non_optimizer_bill_eur"])
    assert savings == pytest.approx(bills.loc[50, "optimizer_saving"] - bills.loc[50, "non_optimizer_saving"])
    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    assert f"{daily.shifted_kwh.sum():g} of my {daily.original_kwh.sum():g} kWh" in article
    assert f"{amount(original)} to {amount(original - savings)}" in article
    for value in (savings * N / 2, bills.loc[50, "gap_eur"], bills.loc[50, "combined_eur"]):
        assert f"| {amount(value)} |" in article
    energy_kwh = daily.original_kwh.sum() * N
    assert f"{energy_kwh:,.0f} kWh" in article
    assert f"{100 * bills.loc[50, 'gap_eur'] / energy_kwh:.2f} euro cents per kWh" in article
    assert f"{100 * bills.loc[50, 'additional_cost_per_household_eur']:.0f} cents" in article
    assert f"day-ahead saving of {amount(savings)}" in article
    assert f"we each pay {amount(bills.loc[100, 'optimizer_bill_eur'])}" in article


@pytest.mark.skipif("hourly" not in TABLES, reason="Local hourly prices required")
def test_article_profiles_and_highlighted_hour():
    hourly = TABLES["hourly"]
    times = pd.to_datetime(hourly.hour_start_local, utc=True).dt.tz_convert("Europe/Stockholm")
    assert len(hourly) * 4 == META["intervals"]
    assert times.diff().dropna().eq(pd.Timedelta(hours=1)).all()
    demand = hourly[["original_kw", "optimized_kw"]]
    np.testing.assert_allclose(demand.groupby(times.dt.date).sum(), META["portfolio"]["daily_kwh"])
    original = hourly.original_kw.groupby(times.dt.hour)
    np.testing.assert_allclose(original.max(), original.min())

    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    peak = hourly.imbalance_eur_mwh.idxmax()
    day = hourly.loc[times.dt.date == times[peak].date()]
    assert peak == day.day_ahead_eur_mwh.idxmin()
    assert times[peak].strftime("%Y-%m-%d %H:%M") == "2026-12-13 06:00"
    added_mw = N * (demand.loc[peak, "optimized_kw"] - demand.loc[peak, "original_kw"]) / 1000
    assert f"{added_mw:.3f} MW" in article
    assert times[hourly.day_ahead_eur_mwh.idxmin()].strftime("%H:%M on %A") in article
    assert times[hourly.day_ahead_eur_mwh.idxmax()].strftime("%H:%M on %A") in article
    for key in ("day_ahead_eur_mwh", "intraday_vwap_eur_mwh", "imbalance_eur_mwh"):
        assert f"{amount(hourly.loc[peak, key])}/MWh" in article
    for i in [hourly.day_ahead_eur_mwh.idxmin(), hourly.day_ahead_eur_mwh.idxmax()]:
        assert f"{amount(hourly.day_ahead_eur_mwh[i])}/MWh" in article
    for i in [peak, hourly.day_ahead_eur_mwh.idxmin()]:
        row = demand.loc[i]
        assert f"{row.original_kw:.2f} to {row.optimized_kw:.2f} kW" in article


@pytest.mark.parametrize("key", ["curves", "intraday_20"])
def test_audited_replay_and_bill_allocation(key):
    curves = TABLES[key]
    assert len(curves) == 101
    assert META["audit"][key]["max_absolute_error_eur"] < 1e-7
    np.testing.assert_allclose(curves.combined_eur, curves.procurement_eur.iloc[0] - curves.procurement_eur)
    np.testing.assert_allclose(
        curves.optimizer_total_eur + curves.non_optimizer_total_eur, curves.combined_eur, atol=1e-8
    )
    np.testing.assert_allclose(
        curves.day_ahead_eur + curves.intraday_eur + curves.imbalance_eur, curves.procurement_eur
    )
    correction = META["portfolio"]["correction"] if key == "curves" else META["comparison_correction"]
    daily = TABLES["daily"].query("correction == @correction")
    end = curves.loc[curves.penetration_pct == 100, "combined_eur"].item()
    assert daily.saving_eur.sum() == pytest.approx(end)
    np.testing.assert_allclose(daily.saving_eur + daily.remaining_days_eur, end)


def test_article_opening_distinguishes_half_and_full_participation():
    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    opening = article.split("## Explore the experiment", 1)[0]
    half, comparison = opening.split("| Weekly savings at 50% participation vs. 0% |", 1)
    main = household_data(CURVES, N)
    other = household_data(TABLES["intraday_20"], N)
    assert f"50% participation ({N // 2:,} of {N:,} households optimizing)" in half
    assert f"An optimizing household saved {amount(main.loc[50, 'optimizer_saving'])}." in half
    assert f"A non-optimizing household paid {amount(-main.loc[50, 'non_optimizer_saving'])} more." in half
    saving = main.loc[0, "procurement_eur"] - main.loc[50, "procurement_eur"]
    assert f"Total electricity procurement expenditure decreased by {amount(saving)}." in half

    table, full = comparison.split("\n\n", 1)
    assert table.startswith(" 80% intraday correction | 20% intraday correction |")
    for label, key in [
        ("Per optimizing household", "optimizer_saving"),
        ("Per non-optimizing household", "non_optimizer_saving"),
        ("Total procurement savings", "combined_eur"),
    ]:
        assert f"| {label} | {amount(main.loc[50, key])} | {amount(other.loc[50, key])} |" in table
    assert "increased participation to **100%**" in full
    assert f"each paid {amount(-other.loc[100, 'optimizer_saving'])} more" in full
    # The last household would already pay (N-1)/N of the full shared charge.
    stay = other.loc[0, "non_optimizer_bill_eur"] + (N - 1) / N * other.loc[100, "additional_cost_per_household_eur"]
    assert amount(stay - other.loc[100, "optimizer_bill_eur"]) in full


def test_intraday_comparison_and_article():
    assert META["portfolio"]["correction"] == 0.8
    assert META["comparison_correction"] == 0.2
    alt = TABLES["intraday_20"]
    np.testing.assert_allclose(alt.day_ahead_eur, CURVES.day_ahead_eur)
    np.testing.assert_allclose(alt.imbalance_eur, 4 * CURVES.imbalance_eur, atol=1e-9)
    np.testing.assert_allclose(alt.intraday_eur, CURVES.intraday_eur / 4, atol=1e-9)
    main, other = (household_data(frame, N) for frame in [CURVES, alt])
    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    for key in ["intraday_eur", "imbalance_eur", "combined_eur", "additional_cost_per_household_eur",
                "optimizer_saving", "non_optimizer_saving"]:
        sign = -1 if key == "intraday_eur" else 1
        assert f"| {amount(sign * main.loc[50, key])} | {amount(sign * other.loc[50, key])} |" in article
    first_loss = other.index[other.optimizer_saving < 0][0]
    assert f"**{first_loss}% participation**" in article
    assert f"**{amount(-other.loc[100, 'combined_eur'])} more**" in article
    sunday = TABLES["daily"].query("correction == 0.2 and day == '2026-12-13'").iloc[0]
    for result in (sunday.saving_eur, sunday.remaining_days_eur):
        assert amount(abs(result)) in article


def test_article_table_uses_the_saved_bills():
    data = household_data(CURVES, N)
    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    for pct in range(0, 101, 25):
        row = data.loc[pct]
        shift = "—" if pct == 0 else amount(row.optimizer_saving)
        stay = "—" if pct == 100 else amount(row.non_optimizer_saving)
        assert f"| {pct}% | {shift} | {stay} | {amount(row.combined_eur, 0)} |" in article
    assert data.optimizer_saving.isna().sum() == data.non_optimizer_saving.isna().sum() == 1


def test_article_shift_limits():
    limits = TABLES["sensitivity"]
    np.testing.assert_array_equal(limits.max_shift_kwh, [0, 2, 4, 6])
    saved = limits.set_index("max_shift_kwh").saving_eur_mwh
    assert saved.loc[0] == 0
    assert saved.loc[META["portfolio"]["max_shift_kwh"]] == pytest.approx(
        CURVES.combined_eur.iloc[-1] / META["energy_mwh"]
    )
    article = (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
    notes = article.split("**Scheduling.**", 1)[1].splitlines()[0]
    assert re.findall(r"€[\d.]+", notes) == [amount(value) for value in saved]


def test_figures_need_only_results_and_match_article(tmp_path, monkeypatch):
    folder = copytree(ROOT / "results", tmp_path / "results")
    monkeypatch.chdir(tmp_path)
    render()
    paths = set(
        re.findall(
            r"!\[.*?\]\((assets/.*?\.png)\)", (ROOT / "ARTICLE.md").read_text(encoding="utf-8")
        )
    )
    assert paths == {f"assets/{p.name}" for p in (ROOT / "assets").glob("*.png")}
    generated = {p.as_posix() for p in Path("assets").glob("*.png")}
    expected = paths if "hourly" in TABLES else {
        "assets/household_savings.png", "assets/intraday_comparison.png"
    }
    assert generated == expected
    for path in generated:
        assert Path(path).read_bytes().startswith(b"\x89PNG")
    with (folder / "curves.csv").open("a") as f:
        f.write("changed")
    with pytest.raises(ValueError, match="differs"):
        render()


def test_public_results_work_without_hourly_prices(tmp_path):
    folder = copytree(ROOT / "results", tmp_path / "results", ignore=ignore_patterns("hourly.csv"))
    assets = tmp_path / "assets"
    render(folder, assets)
    assert {p.name for p in assets.iterdir()} == {"household_savings.png", "intraday_comparison.png"}
    # A missing private table is allowed, but a present table must still pass its checksum.
    (folder / "hourly.csv").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="hourly.csv differs"):
        render(folder, assets)
