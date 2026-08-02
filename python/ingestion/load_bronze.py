"""Load raw synthetic extracts into the bronze layer of the local DuckDB warehouse.

Bronze is an immutable, schema-on-read copy of the source extracts — no cleaning,
no deduplication, no type enforcement beyond what DuckDB infers from CSV. This
mirrors how a Fabric Lakehouse bronze zone or a raw landing schema in a warehouse
would be populated by a Data Factory copy activity, before any conformance runs.
"""
from __future__ import annotations

import logging
from pathlib import Path

import duckdb

LOG = logging.getLogger("ai_governance.ingestion")

RAW_TABLES = [
    "business_units", "owners", "vendors", "ai_systems", "model_versions", "ai_use_cases",
    "datasets", "use_case_datasets", "impacted_stakeholders", "control_assessments", "approvals",
    "review_schedule", "human_oversight", "incidents", "monitoring_results", "vendor_risk_assessments",
    "exceptions",
]
REFERENCE_TABLES = ["control_library"]


def load(con: duckdb.DuckDBPyConnection, raw_dir: Path, reference_dir: Path) -> dict[str, int]:
    con.execute("create schema if not exists bronze")
    counts: dict[str, int] = {}
    for name in RAW_TABLES:
        path = raw_dir / f"{name}.csv"
        con.execute(f"create or replace table bronze.{name} as select * from read_csv_auto(?, header=true)", [str(path)])
        counts[name] = con.execute(f"select count(*) from bronze.{name}").fetchone()[0]
    for name in REFERENCE_TABLES:
        path = reference_dir / f"{name}.csv"
        con.execute(f"create or replace table bronze.{name} as select * from read_csv_auto(?, header=true)", [str(path)])
        counts[name] = con.execute(f"select count(*) from bronze.{name}").fetchone()[0]
    LOG.info("Loaded %s bronze tables: %s", len(counts), counts)
    return counts


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    connection = duckdb.connect(str(root / "data/processed/governance_register.duckdb"))
    load(connection, root / "data/raw", root / "data/reference")
    connection.close()
