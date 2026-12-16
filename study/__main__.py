"""Stage 1. Simulate a supplied SE4 market file and save audited aggregate results."""

import argparse
import json
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

from .experiments import COMPARISON_CORRECTION, analyse
from .model import read_market, settings


def simulate(source, config=Path("study.toml"), output=Path("results")):
    source, config, output = map(Path, (source, config, output))
    market = read_market(source)
    portfolio = settings(config)
    tables, audit = analyse(market, portfolio)
    days = market.index.normalize().nunique()
    metadata = {
        "area": "SE4",
        "first_day": str(market.index[0].date()),
        "last_day": str(market.index[-1].date()),
        "intervals": len(market),
        "energy_mwh": days * portfolio.daily_kwh * portfolio.households / 1000,
        "portfolio": asdict(portfolio),
        "comparison_correction": COMPARISON_CORRECTION,
        "input_sha256": sha256(source.read_bytes()).hexdigest(),
        "config_sha256": sha256(config.read_bytes()).hexdigest(),
        "audit": audit,
        "files": {},
    }
    output.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        path = output / f"{name}.csv"
        frame.to_csv(path, index=False, lineterminator="\n")
        metadata["files"][path.name] = sha256(path.read_bytes()).hexdigest()
    (output / "metadata.json").write_text(
        json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"{len(market)} intervals, {days} days. Saved aggregate results to {output}")
    for name, check in audit.items():
        print(
            f"{name} verified {check['rows_verified']} rows, "
            f"max difference {check['max_absolute_error_eur']:.3g} EUR"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Local SE4 market CSV")
    parser.add_argument("--config", type=Path, default=Path("study.toml"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    simulate(args.input, args.config, args.output)
