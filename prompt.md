# When Everyone Optimizes: Who Wins, Who Loses?

> **Original research brief.** The final study focuses on the fixed-price comparison of two intraday trading strategies. The price-impact, forecasting, cost-allocation and portfolio-size experiments below were part of the original proposal. See the [README](README.md) for the current inputs, outputs and reproduction steps.

## Research objective

Investigate how the economic value of consumer-side electricity optimisation changes as participation rises from 0% to 100% within one retailer’s portfolio.

- How do individual savings change as more households participate?
- Do non-optimising households indirectly pay for others’ optimisation?
- How are costs and benefits distributed between customers and the retailer?
- At what point, if any, does further optimisation stop reducing procurement expenditure?

Diminishing benefits are a hypothesis. Report counterexamples and explain which patterns follow directly from the assumptions.

## Study design

Use complete SE4 delivery days at 15-minute resolution. Validate UTC and Stockholm timestamps, coverage, units, day-ahead prices, intraday VWAP, trading volumes and actual imbalance prices. Use EUR/MWh, signed MWh and EUR. Keep market files private.

Use the parameters in [study.toml](study.toml). Generate one original household profile and solve one household linear programme per delivery day using only day-ahead prices. Preserve daily energy and fixed demand. Enforce the flexible power limit and cap the energy shifted away from the original schedule, counting each transfer once. Save and audit daily solutions. Reuse the profiles for every participation level and portfolio size. Model the retailer’s anticipated purchases, intraday correction and residual imbalance settlement.

Require the retailer to break even on procurement in the main case. Allocate the full difference between procurement cost and day-ahead bills uniformly per kWh through ‘additional cost’. Refund a negative gap. This is a hypothetical contract.

Compare a fixed-price replay with low, medium and high intraday price impact. Use volume only as a scale reference. Keep day-ahead prices fixed. Test sensitivity to individual days, flexible share, anticipation, correction, cost allocation and portfolio size.

Compare 80% intraday correction and 20% imbalance settlement with 20% intraday correction and 80% imbalance settlement. Apply these shares to every signed quarter-hour mismatch. Reuse the same household schedules and cost-neutral billing rule. Audit both participation sweeps and compare household bills, portfolio procurement costs and the effect of omitting each day.

## Deliverable

Follow [AGENTS.md](AGENTS.md). First run the simulation and save audited results. Next use a separate Python process to turn those results into static figures. Finally draft one self-contained Markdown article with local image links for GitHub.

Show how day-ahead, intraday and imbalance prices vary through the week. Explain the intraday benchmark and which prices households can use when scheduling. Compare one household’s original and optimised demand on the same timeline. State the shared baseline assumption and explain any averaging used for display.

Compare one household in each group, group totals, average customer savings, retailer margin and combined procurement benefit. Separate the advantage of switching from savings against zero participation. Distinguish a zero marginal return from a zero cumulative return. Avoid conclusions about market-wide adoption, welfare or physical efficiency from this portfolio experiment.
