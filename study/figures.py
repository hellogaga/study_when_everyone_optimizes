"""Stage 2. Read saved simulation results and render static article assets."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

INK = "#142f43"
TEAL = "#007768"
RUST = "#bd481d"
BLUE = "#3364ad"
PLUM = "#844593"
MUTED = "#496175"


def read_results(folder):
    folder = Path(folder)
    meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    tables = {}
    for key in ("curves", "intraday_20", "hourly", "optimization", "daily", "sensitivity"):
        path = folder / f"{key}.csv"
        # A public checkout omits the hourly market prices.
        if key == "hourly" and not path.exists():
            continue
        if sha256(path.read_bytes()).hexdigest() != meta["files"][path.name]:
            raise ValueError(f"{path.name} differs from the saved simulation. Rerun stage 1.")
        tables[key] = pd.read_csv(path, float_precision="round_trip")
    for key in ("curves", "intraday_20"):
        if meta["audit"][key]["rows_verified"] != len(tables[key]):
            raise ValueError(f"Incomplete audit for {key}")
    return meta, tables


def household_data(curves, households):
    """Compare final bills with the original bill and check both group totals."""
    df = curves.set_index("penetration_pct").copy()
    np.testing.assert_array_equal(df.index, np.arange(101))
    baseline = df.loc[0, "non_optimizer_bill_eur"]
    share = df.index.to_numpy() / 100
    for group, fraction in (("optimizer", share), ("non_optimizer", 1 - share)):
        savings = baseline - df[f"{group}_bill_eur"]
        np.testing.assert_array_equal(savings.isna(), fraction == 0)
        np.testing.assert_allclose(
            savings.fillna(0) * households * fraction,
            df[f"{group}_total_eur"],
            atol=1e-8,
            rtol=1e-10,
        )
        df[f"{group}_saving"] = savings
    return df


def amount(value, decimals=2):
    return ("−" if value < 0 else "") + f"€{abs(value):,.{decimals}f}"


def profile_chart(meta, hourly, *, prices):
    """Align the two figures on the hour with the highest mean imbalance price."""
    df = hourly.copy()
    df.index = pd.to_datetime(df.hour_start_local, utc=True).dt.tz_convert("Europe/Stockholm")
    peak = df.imbalance_eur_mwh.idxmax()
    focus = df.loc[df.index.date == peak.date()]
    fig = Figure(figsize=(10.5, 6.7), facecolor="white", dpi=160)
    title = "Electricity prices across the week" if prices else "One household before and after shifting"
    fig.text(0.09, 0.93, title, fontsize=19, weight="bold", color=INK)
    fig.text(
        0.09, 0.875,
        f"{meta['area']}   /   {meta['first_day']} – {meta['last_day']}   /   "
        "Hourly averages   /   Stockholm time",
        fontsize=11, color=MUTED,
    )
    top, bottom = [fig.add_axes([0.09, y, 0.88, 0.248]) for y in (0.54, 0.155)]
    for ax in (top, bottom):
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors=MUTED, labelsize=10)
        ax.grid(axis="y", color="#dce5eb", linewidth=0.8)
        ax.axhline(0, color="#8196a4", lw=1)
        ax.margins(y=0.12)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.locator_params(axis="y", nbins=5, integer=True)
        if ax is bottom and not prices:
            ax.set_xlim(0, len(focus))
            ticks = np.arange(0, len(focus), 3)
            ax.set_xticks(ticks, focus.index[ticks].strftime("%H:%M"))
            start = focus.index.get_loc(peak)
            ax.axvspan(start, start + 1, color="#fbe8c5", zorder=-1)
        else:
            ax.set_xlim(0, len(df))
            starts = np.flatnonzero(df.index.hour == 0)
            centres = (starts + np.r_[starts[1:], len(df)]) / 2
            stride = max(1, int(np.ceil(len(starts) / 8)))
            ax.set_xticks(centres[::stride], df.index[starts[::stride]].strftime("%a %d"))
            for x in starts[1:]:
                ax.axvline(x, color="#c6d3db", lw=0.8)
            start = df.index.get_loc(focus.index[0])
            ax.axvspan(start, start + len(focus), color="#fdf3e0", zorder=-1)
            ax.axvline(df.index.get_loc(peak) + 0.5, color="#9d6c1a", lw=1.3, ls="--")

    def panel(ax, sample, label, series):
        ax.set_title(label, loc="left", fontsize=11, pad=11, color=INK, weight="bold")
        for key, name, colour in series:
            ax.stairs(sample[key], baseline=None, color=colour, lw=2, label=name)
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1.02), borderaxespad=0,
                  ncol=len(series), frameon=False, labelcolor=INK, fontsize=10.5)

    if prices:
        panel(top, df, "Market prices (EUR/MWh)", [
            ("day_ahead_eur_mwh", "Day-ahead", BLUE),
            ("intraday_vwap_eur_mwh", "Intraday VWAP", RUST),
        ])
        panel(bottom, df, "Imbalance settlement (EUR/MWh)", [
            ("imbalance_eur_mwh", "Imbalance price", PLUM),
        ])
        note = f"Highest hourly imbalance price   /   {peak:%a %d %b, %H:%M}   /   "
        note += f"{amount(df.loc[peak, 'imbalance_eur_mwh'])}/MWh"
    else:
        lines = [("original_kw", "Original", RUST), ("optimized_kw", "Optimised", TEAL)]
        panel(top, df, "Household demand (kW)", lines)
        panel(bottom, focus, f"{peak:%A %d %B} (kW)", lines)
        for ax in (top, bottom):
            ax.set_ylim(0, top.get_ylim()[1])
        row = df.loc[peak]
        note = (
            f"Hour of highest imbalance price   /   {peak:%a %H:%M}   /   "
            f"Original {row.original_kw:.2f} kW   /   Optimised {row.optimized_kw:.2f} kW"
        )
    fig.text(0.09, 0.043, note, color=INK, fontsize=11)
    return fig


def households_chart(meta, data):
    fig = Figure(figsize=(10, 5.85), facecolor="white", dpi=160)
    fig.text(0.10, 0.915, "How much does one household save?", fontsize=19, weight="bold", color=INK)
    fig.text(
        0.10, 0.852,
        f"{meta['area']}   /   {meta['first_day']} – {meta['last_day']}   /   "
        f"{meta['portfolio']['households']:,} households   /   Fixed-price replay",
        fontsize=11, color=MUTED,
    )
    ax = fig.add_axes([0.105, 0.21, 0.85, 0.55])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce5eb", linewidth=0.8)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=MUTED, labelsize=11)
    ax.axhline(0, color="#8196a4", lw=1.2)
    ax.set_title("Saving per household (EUR)", loc="left", fontsize=11, pad=10, color=INK)
    ax.set_xlim(-1, 101)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_xlabel("Share of households optimising", labelpad=8, color=MUTED, fontsize=11)
    for values, colour, marker, name in [
        (data.optimizer_saving, TEAL, "o", "Optimising household"),
        (data.non_optimizer_saving, RUST, "D", "Non-optimising household"),
    ]:
        ax.plot(data.index, values, color=colour, label=name, lw=3)
        for pct in (0, 50, 100):
            y = values.loc[pct]
            if pd.isna(y):
                continue
            ax.scatter(
                pct,
                y,
                color=colour,
                s=48,
                marker=marker,
                zorder=4,
                edgecolor="white",
                linewidth=0.9,
            )
            if pct == 50:
                ax.annotate(
                    amount(y),
                    (pct, y),
                    xytext=(0, -20 if marker == "D" else 11),
                    textcoords="offset points",
                    ha="center",
                    color=colour,
                    fontsize=12,
                    weight="bold",
                )
    ax.margins(y=0.16)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.2f}"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.27), ncol=2,
              fontsize=10.5, frameon=False, labelcolor=INK, columnspacing=1.6)
    return fig


def correction_chart(meta, base, comparison):
    """Compare household savings on identical axes at both correction shares."""
    fig = Figure(figsize=(10.5, 6), facecolor="white", dpi=160)
    fig.text(0.085, 0.915, "How much of the mismatch is traded intraday?",
             fontsize=18, weight="bold", color=INK)
    fig.text(0.085, 0.85,
             f"{meta['area']}   /   {meta['first_day']} – {meta['last_day']}   /   "
             f"{meta['portfolio']['households']:,} households   /   Fixed-price replay",
             fontsize=11, color=MUTED)
    left = fig.add_axes([0.09, 0.235, 0.40, 0.50])
    right = fig.add_axes([0.56, 0.235, 0.40, 0.50], sharey=left)
    for ax, data, share in [
        (left, base, meta["portfolio"]["correction"]),
        (right, comparison, meta["comparison_correction"]),
    ]:
        ax.set_title(f"{share:.0%} intraday  /  {1-share:.0%} imbalance",
                     loc="left", fontsize=12, color=INK, weight="bold", pad=12)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors=MUTED, labelsize=10)
        ax.grid(axis="y", color="#dce5eb", lw=0.8)
        ax.set_axisbelow(True)
        ax.axhline(0, color=MUTED, lw=1.1)
        ax.axvline(50, color="#8196a4", ls=":", lw=1)
        ax.set_xlim(-2, 102)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.margins(y=0.12)
        for values, colour, marker, name in [
            (data.optimizer_saving, TEAL, "o", "Optimising household"),
            (data.non_optimizer_saving, RUST, "D", "Non-optimising household"),
        ]:
            ax.plot(data.index, values, color=colour, lw=2.7, label=name)
            for pct in (0, 50, 100):
                y = values.loc[pct]
                if pd.isna(y):
                    continue
                ax.scatter(pct, y, marker=marker, s=42, color=colour, edgecolor="white", zorder=4)
                if pct:
                    offset = (0, 22 if pct == 100 else 12) if marker == "o" else (0, -20)
                    ax.annotate(amount(y), (pct, y), xytext=offset,
                                textcoords="offset points", ha="right" if pct == 100 else "center",
                                fontsize=10.5, color=colour, weight="bold",
                                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    left.set_ylabel("Weekly saving per household (EUR)", fontsize=10.5, color=INK)
    fig.text(0.52, 0.12, "Share of households optimising", ha="center", color=MUTED, fontsize=11)
    fig.legend(*left.get_legend_handles_labels(), loc="lower center", ncol=2,
               frameon=False, labelcolor=INK, fontsize=11)
    return fig


def render(results=Path("results"), assets=Path("assets")):
    meta, tables = read_results(results)
    data = household_data(tables["curves"], meta["portfolio"]["households"])
    comparison = household_data(tables["intraday_20"], meta["portfolio"]["households"])
    figures = {
        "household_savings": households_chart(meta, data),
        "intraday_comparison": correction_chart(meta, data, comparison),
    }
    if "hourly" in tables:
        figures["weekly_prices"] = profile_chart(meta, tables["hourly"], prices=True)
        figures["household_profiles"] = profile_chart(meta, tables["hourly"], prices=False)
    else:
        print("Skipping the price and demand charts. Run the simulation locally to generate hourly.csv.")
    assets = Path(assets)
    assets.mkdir(parents=True, exist_ok=True)
    for name, figure in figures.items():
        figure.savefig(assets / f"{name}.png")
    print(f"Generated {len(figures)} figures from {results} in {assets}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("results"))
    parser.add_argument("--assets", type=Path, default=Path("assets"))
    args = parser.parse_args()
    render(args.results, args.assets)
