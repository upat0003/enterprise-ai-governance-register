# Technical Interview Explanation Guide

Answers to the questions a technical interviewer is likely to ask about this project, written
so they can be delivered conversationally rather than read from a script.

## "Walk me through the architecture."
Medallion architecture on DuckDB locally, designed to map onto Microsoft Fabric: bronze holds
18 raw extracts exactly as generated; silver standardises status-value casing/whitespace and
computes referential-integrity flags without dropping bad rows; gold is a star schema
(`dim_use_case`, `dim_system`, `dim_owner`, `dim_vendor`, `dim_dataset`, `dim_control` plus
seven fact/bridge tables) that Power BI reads directly. `sql/` and `dbt/` express the same
transformations for the parts of the stack that would run as dbt-on-Fabric in production;
`python/` is the executable local pipeline. See `docs/architecture.md`.

## "Why rule-based, not machine learning, for the risk classifier?"
Because the labelled ground truth for AI risk tier does not exist in volume anywhere in a real
organisation starting this programme — you cannot train a supervised model on data you don't
have. A documented, weighted rule set is auditable, explainable to a board without a data
science translator, and testable against whatever human-reviewed sample does exist. I built
that validation deliberately: `python/models/risk_classifier.evaluate_against_manual_review`
checks the rule engine against 91 use cases with a prior human tier and reports a real accuracy
(73.6%), a full confusion matrix, and per-tier precision/recall — including being honest that
the Low-tier support (n=2) is too small to trust. That evaluation methodology is the more
interesting engineering decision than the classifier itself.

## "What data-quality problems does the synthetic data actually contain?"
Deliberately, not incidentally: ~18% ownership gaps concentrated in shadow systems, status
fields with inconsistent casing/whitespace before silver conformance, ~4% of Closed incidents
missing a close date, a few vendors never risk-assessed, duplicate use-case names from
double-registration, and orphan foreign keys at a small, realistic rate. `governance/
data_quality_rules.yml` defines ten scored rules; `python/transformation/build_silver.py`
computes pass rates against them every run (96.8% overall this cycle) and writes the results
to `powerbi/data/data_quality_results.csv` rather than silently cleaning the mess away.

## "How would this actually run in production / at scale?"
Swap `data/raw` extracts for real source-system feeds landed by Data Factory into a Fabric
Lakehouse bronze zone; point the `dbt/profiles.yml` target at Fabric Warehouse instead of a
local DuckDB file — the SQL in `dbt/models/` is written in portable ANSI-ish SQL for exactly
that move. The Python governance-assist logic is pure pandas with no DuckDB-specific calls, so
it can run as a Fabric notebook or an Azure Function on a schedule. `configs/monitoring.yml ->
dev_mode_use_cases` documents the small (40 use case) mode for fast local iteration versus the
default 260 used for the packaged screenshots.

## "What would you build next if you had another two weeks?"
Automated purpose-drift detection (flagging a use case whose actual data access diverges from
its declared purpose), a real approval workflow UI instead of CSV-driven approvals, and
expanding the human-reviewed ground-truth sample so the classifier evaluation has enough
support in the Low tier to report a trustworthy precision/recall there too.

## "Show me the trickiest bug you hit building this."
Two, both in the synthetic generator: `pandas.itertuples()` raises on column names starting
with an underscore (I'd used `_is_shadow` as an internal working column — namedtuple field
names can't start with `_`), and my first pass at review-schedule dates produced a 90% overdue
rate because I drew `last_review_date` uniformly from a two-year window without anchoring
`next_review_date` to a fixed "as of" reference date — the fix was to generate dates backward
from today with controlled probability buckets (on-schedule / overdue / critically overdue)
instead of forward from an arbitrary past date.

## "How is this tested?"
`tests/` covers the synthetic generator's referential integrity and expected messiness rates,
the risk classifier's score-to-tier boundary conditions and keyword override, the documentation
gap detector's control-to-requirement mapping, and the DuckDB bronze/silver load. CI
(`.github/workflows/ci.yml`) runs the full pipeline end-to-end on every push as a smoke test, in
addition to the unit tests, so a broken pipeline fails loudly rather than shipping stale CSVs.
