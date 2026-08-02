# Notebooks

`01_portfolio_exploration.ipynb` is a lightweight analyst notebook over the same
`powerbi/data/*.csv` exports the Power BI report reads, so results reconcile exactly with the
dashboard. Run `python -m python.run_pipeline` from the repository root first.

In a Fabric deployment, this notebook's queries would run directly against the gold Warehouse
tables instead of CSV exports; the logic is identical either way.
