# When Everyone Optimizes: Who Wins, Who Loses?

[Read the article](ARTICLE.md) · [View all four figures](assets/) · [Blank CSV template](market_data_SE4.example.csv) · [Input format](#input-and-units)

What happens to my electricity bill if my neighbours switch to the cheapest hours? This study replays 8–14 December 2026 in southern Sweden (SE4) for 1,000 simulated households. It compares 80% and 20% intraday correction at fixed market prices. The retailer breaks even on purchases in both cases.

![Weekly savings per household at different participation levels for the two intraday trading strategies.](assets/intraday_comparison.png)

## Quick start without market data

The repository includes four figures, the aggregate simulation results and a [header-only CSV template](market_data_SE4.example.csv). The original market observations and hourly price table stay local.

With Python 3.11–3.13 and [uv](https://docs.astral.sh/uv/), run these commands from the repository root to verify the saved results and regenerate the two savings charts.

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m study.figures --assets private/figures
```

Tests requiring local data skip automatically. Both the price and household demand charts use the hour of peak imbalance prices. Regenerating those two charts requires the local hourly table from a full run.

## Replay the study with local market data

1. If you already have `market_data_SE4.csv` in the repository root, keep it in place. Otherwise, copy [market_data_SE4.example.csv](market_data_SE4.example.csv) to `market_data_SE4.csv` in the same folder.
2. Fill **only the local copy** with your own authorised observations using the [six required columns](#input-and-units). The template must stay blank. Git ignores the local input and the `private/` directory.
3. Run the following commands from the repository root. They write your results and all four charts under `private/`, leaving the article’s files unchanged.

```sh
uv sync --locked
uv run --locked python -m study --input market_data_SE4.csv --output private/results
uv run --locked python -m study.figures --results private/results --assets private/figures
```

[The simulator](study/__main__.py) reads [study.toml](study.toml) and the supplied CSV. It validates complete Stockholm delivery days, solves one [household optimisation](#household-optimisation) per day and simulates trading and billing. The [independent audit](study/audit.py) checks the daily schedules and recalculates settlement at every participation level.

The [figure generator](study/figures.py) checks the saved CSV hashes and reconciles each household bill with the corresponding group total. You can rerun the last command without the original market file.

## Simulation outputs

The [reference results](results/) correspond to the article. The example above writes the same file types to `private/results/`. Results depend on the input prices and dates.

| Saved file | Contents |
| --- | --- |
| [curves.csv](results/curves.csv) | Main case with 80% intraday correction. Bills, savings and procurement costs for 101 participation levels |
| [intraday_20.csv](results/intraday_20.csv) | The same sweep with 20% traded intraday and 80% settled at the imbalance price |
| `hourly.csv` (local only) | Hourly means of the three prices and one household’s original and optimised demand |
| [optimization.csv](results/optimization.csv) | One row per daily household solution with energy totals, energy shifted, peak flexible power and day-ahead costs before the shared charge |
| [daily.csv](results/daily.csv) | Procurement savings in euros at full participation for each day and the remaining days, by intraday share (`correction`) |
| [sensitivity.csv](results/sensitivity.csv) | Full-participation savings per MWh at different daily shift limits for the main intraday share |
| [metadata.json](results/metadata.json) | Coverage, parameters, input and configuration hashes, audit results and CSV hashes |

The [price](assets/weekly_prices.png) and [household](assets/household_profiles.png) charts highlight the hour with the highest average imbalance price. Each row of `hourly.csv` starts on a Stockholm clock hour with its UTC offset. Prices are simple means of four equal-duration delivery periods. Intraday volume weighting applies within each 15-minute contract. The simulator divides each household’s quarter-hour kWh by 0.25 hours to get kW before averaging over the hour. The hourly means are for display only. All scheduling, trades and settlement use the original 15-minute resolution.

## Comparing intraday correction shares

For each quarter-hour the mismatch is actual demand minus the day-ahead purchase, in MWh. The company trades a fraction of this signed quantity intraday and settles the remainder at the imbalance price. A surplus produces a negative quantity. The [comparison run](study/experiments.py) changes only the intraday fraction from the configured `correction` to 0.20. Both runs reuse the same household schedules. Their fractions appear in [metadata.json](results/metadata.json) as `portfolio.correction` and `comparison_correction`.

The intraday cost is the sum of each signed intraday quantity times its contract VWAP. Imbalance cost uses the residual quantity and its corresponding settlement price. A negative cost represents net income. Both strategies allocate the entire difference between procurement cost and day-ahead household bills across all kWh.

## Household optimisation

The [household model](study/model.py) uses a midnight-to-midnight Stockholm horizon. Each day in this study has 96 quarter-hours. For interval $t$, let $f_t$ be the generated fixed load in kWh and $p_t$ the day-ahead price in EUR/MWh. The fixed profile has peaks around 07:00 and 18:00 and sums to 14 kWh. Original consumption is $f_t + b$ where $b = 6/96$ kWh. Optimised consumption is $f_t + x_t$.

The household minimises its day-ahead energy charge in euros. The solver drops the constant fixed cost and the positive unit conversion factor when finding the minimum.

$$
\min_{x,z} \quad \frac{1}{1000}\sum_{t=1}^{96} p_t(f_t+x_t)
$$

$$
\begin{aligned}
\sum_t x_t &= 6 & 0 \le x_t &\le 3 \times 0.25 = 0.75 \\
\sum_t z_t &\le 4 & z_t &\ge x_t-b, \quad z_t \ge 0
\end{aligned}
$$

The auxiliary variables $z_t$ bound the increases above the original flexible load. Since the daily energy is fixed, the increases equal the reductions in total. The reported shift is $\sum_t \max(0,x_t-b)$, measured **before** hourly averaging. The 4 kWh daily allowance (`max_shift_kwh`) is an experimental assumption. A zero allowance preserves the original schedule. Each day stands alone.

SciPy’s HiGHS solver runs seven times for the reference week. Equal-price intervals share their allocation evenly. Participation and portfolio size only change how many copies of each profile enter settlement. Intraday and imbalance prices enter after the household decision.

The audit independently moves energy from the highest-priced occupied intervals to the cheapest intervals with room, stopping when the allowance runs out or no price improvement remains. This works because every transfer has the same energy conversion and there are no constraints linking adjacent intervals. The sensitivity runs with a different shift allowance use this direct solution. The replay tests compare each of those alternatives with the linear programme.

## Input and units

Use a UTF-8, comma-separated file with this [header](market_data_SE4.example.csv) and one row per 15-minute interval. Include consecutive, completed Stockholm delivery days in chronological order, without gaps or duplicates. The article uses seven days (672 rows). Other complete periods are supported.

```csv
timestamp_utc,timestamp_local,area,spot_price_eur_mwh,intraday_vwap_eur_mwh,imbalance_price_eur_mwh
```

Both timestamps must identify the same interval start. Supply all three prices as finite decimal numbers in EUR/MWh, using a decimal point and no currency symbol.

| Column | Required value |
| --- | --- |
| `timestamp_utc` | ISO 8601 timestamp with UTC offset `+00:00` or `Z`. |
| `timestamp_local` | ISO 8601 timestamp in `Europe/Stockholm` with the applicable offset, `+01:00` or `+02:00`. |
| `area` | `SE4` on every row. |

| Price column (EUR/MWh) | Role in the simulation |
| --- | --- |
| `spot_price_eur_mwh` | The [ENTSO-E Transparency Platform](https://transparencyplatform.zendesk.com/hc/en-us/articles/16647234190100-Energy-Prices-12-1-D) spot price guides scheduling and prices the initial purchase and household energy charges. The model assumes a day-ahead auction. The auction type is unconfirmed. |
| `intraday_vwap_eur_mwh` | The [Nord Pool intraday](https://www.nordpoolgroup.com/en/services/power-market-data-services/intraday-market-data/) volume-weighted average price values the retailer’s purchases and sales. |
| `imbalance_price_eur_mwh` | The [eSett](https://opendata.esett.com/) imbalance price applies to the remaining mismatch. The [Nordic Imbalance Settlement Handbook §7.1.1](https://www.esett.com/handbook/) explains the Swedish single-price rule. |

The portfolio share is in percentage points. Monetary totals and household bills use EUR. Rates use EUR/MWh. Signed quantities are positive for purchases and negative for sales. Where a group has no members, its total is zero and its average is blank.

## Data sources and reuse

The [price chart](assets/weekly_prices.png) shows hourly averages of market prices from the ENTSO-E Transparency Platform, Nord Pool and eSett. The household schedules, bills and trades are simulated. The [article](ARTICLE.md#which-market-data-did-i-use) explains how each source enters the calculation.

The market data remain subject to the providers’ terms. Check the [ENTSO-E reuse terms and open-data list](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions), [Nord Pool redistribution licences](https://www.nordpoolgroup.com/en/services/power-market-data-services/faq/faq-premium-container/what-kind-of-redistribution-licences-do-you-have/) and [eSett Open Data terms](https://opendata.esett.com/terms) before redistributing prices or derived results.
