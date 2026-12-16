# Working on this study

Read [the research brief](prompt.md), [run instructions](README.md) and [draft article](ARTICLE.md). This is an independent GitHub research repository. Work only here. Keep website integration, Hugo, preview servers, deployment and playground development outside this repository.

## Workflow

1. **Simulate.** Run `uv run --locked python -m study --input market_data_SE4.csv` when the authorised local file is available. Keep [study/__main__.py](study/__main__.py) independent of plotting. Validate the source, reconcile settlement and preserve the independent audit. Save only aggregate tables and metadata in `results/`.
2. **Process saved results.** Run `uv run --locked python -m study.figures`. Every article picture must be reproducible by [study/figures.py](study/figures.py) from the saved tables alone. Derive every point, marker, numeric label and threshold from the run. Never edit PNGs by hand. Preserve input and result checksums.
3. **Draft.** Maintain one [ARTICLE.md](ARTICLE.md) with relative links to the PNGs in `assets/`. Review every number, caption and conclusion against the saved results after changes. Keep README focused on reproduction.

## Guardrails

- Use the supplied market observations only. Never invent, download or substitute market data. If the private source is unavailable, work from verified saved results and state which checks could run.
- In the article, cite the source of each market input the simulation uses and explain its role and any limits on interpretation. Omit unused fields. Keep source field names, units and conversions in the README.
- Keep the retailer cost-neutral in the main case. Explain the per-kWh additional cost or credit at the start. Treat partial pass-through as sensitivity analysis.
- Solve one reference household schedule per day and reuse it across portfolio scenarios. Measure shifted energy from quarter-hour changes before aggregation. Test the daily shift limit, conservation, power bounds and the independent price-order solution.
- Distinguish individual savings, group totals, procurement savings and marginal benefits. An empty group contributes zero euros and has no average. Show both 0% and 100% correctly.
- Run `uv run --locked pytest -q`. Test figure regeneration from a clean copy without the raw input. Inspect the figures and verify article links.
- Keep raw observations, interval data, credentials, caches and temporary exports out of Git. Use local Git and the authenticated `gh` CLI for GitHub. Review the file list and data rights. Obtain owner approval before creating a remote, pushing or publishing.
