# scripts

Run from the package folder with `environment/.venv/bin/python`.

- `run_dev_baseline.py`, `dev_power_check.py`: the development baseline and the cohort sizing, run before the seal.
- `run_extension.py <trace folder> [run folder]`: the sealed extension. Checks the seal, refuses to overwrite a run folder, writes one receipt per trace and uses the reserve trace on a failure.
- `analyze_extension.py [run folder]`: the sealed primary analysis, writes `analysis.json` in the run folder.
- `summarize_extension.py`: secondary measures after the run (not sealed), writes `results/extension-secondary.json`.
- `add_per_unit_claim.py`: writes claim C16 (the per-unit values the site shows) from the run's results.
- `receipt.py`: the receipt helper.

The sealed files are listed in `results/freeze.json`. Do not edit them; a change needs an amendment and a new run folder.
