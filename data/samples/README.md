# Sample Data

Small (15-row) previews of three core tables for quick browsing without running the pipeline:
`ai_use_cases_sample.csv`, `ai_systems_sample.csv`, `incidents_sample.csv`.

Run `python -m python.run_pipeline --use-cases 260` to regenerate the full, deterministic
(seeded) source files in `data/raw/`, the DuckDB warehouse in `data/processed/`, and the Power
BI exports in `powerbi/data/`. Use `--use-cases 40 --dev-mode` (or the `--dev-mode` flag) for a
fast local iteration cycle. All data is synthetic and contains no real individuals,
organisations or vendors.
