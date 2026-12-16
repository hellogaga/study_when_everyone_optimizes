# When Everyone Optimizes: Who Wins, Who Loses?

[Read the article](ARTICLE.md) · [View the figures](assets/) · [Browse the results](results/)

Use Python 3.11–3.13 and [uv](https://docs.astral.sh/uv/). Run all commands from the repository root.

## Check the results without market data

Verify the saved results and regenerate the two savings charts in `private/figures/`. Tests that need local prices skip automatically.

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m study.figures --assets private/figures
```

## Run the simulation with your own data

Copy the [blank CSV template](market_data_SE4.example.csv) to `market_data_SE4.csv` in the repository root. If you already have this file, keep it. Fill only the local copy.

Use a comma-separated UTF-8 file with one row per 15-minute interval. Include complete, consecutive days in Stockholm time, in order, without gaps or duplicates.

| Column | Required value |
| --- | --- |
| `timestamp_utc` | Interval start in ISO 8601 format with `Z` or `+00:00` |
| `timestamp_local` | Same start in Stockholm time with `+01:00` or `+02:00` |
| `area` | `SE4` |
| `spot_price_eur_mwh` | Day-ahead price |
| `intraday_vwap_eur_mwh` | Volume-weighted average price for the 15-minute intraday contract |
| `imbalance_price_eur_mwh` | Imbalance settlement price |

Enter all three prices in EUR/MWh using a decimal point and no currency symbol.

```sh
uv sync --locked
uv run --locked python -m study --input market_data_SE4.csv --output private/results
uv run --locked python -m study.figures --results private/results --assets private/figures
```

Find the tables in `private/results/` and all four charts in `private/figures/`. Git ignores `market_data_SE4.csv` and `private/`.

## Household optimisation

The [model](study/model.py) shifts flexible demand to the cheapest day-ahead intervals. To try different household settings, copy [study.toml](study.toml) to `private/study.toml`, edit the copy and add `--config private/study.toml` to the simulation command.
