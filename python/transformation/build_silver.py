"""Conform bronze extracts into validated silver tables and score data-quality rules.

Conformance in this layer is deliberately narrow and auditable: standardise casing/
whitespace on free-typed status fields, coerce dates, and flag (not silently drop)
records that fail referential-integrity or rule checks so the governance-assist
logic downstream can reason about known-bad rows rather than hide them.
"""
from __future__ import annotations

import logging
from pathlib import Path

import duckdb
import pandas as pd

from python.utils import ROOT, load_yaml

LOG = logging.getLogger("ai_governance.transformation")

STATUS_CANONICAL = {
    "active": "Active", "piloting": "Piloting", "retired": "Retired",
    "proposed": "Proposed", "shadow / unmanaged": "Shadow / Unmanaged", "shadow/unmanaged": "Shadow / Unmanaged",
}


def _clean_status(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().map(STATUS_CANONICAL).fillna(series)


def load_bronze_frames(con: duckdb.DuckDBPyConnection) -> dict[str, pd.DataFrame]:
    tables = con.execute("select table_name from information_schema.tables where table_schema='bronze'").fetchall()
    return {t[0]: con.execute(f"select * from bronze.{t[0]}").fetchdf() for t in tables}


def conform(frames: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    silver = {k: v.copy() for k, v in frames.items()}
    silver["ai_systems"]["status"] = _clean_status(silver["ai_systems"]["status"])
    silver["ai_use_cases"]["use_case_status"] = _clean_status(silver["ai_use_cases"]["use_case_status"])
    for date_col, table in [("go_live_date", "ai_use_cases"), ("first_deployed_date", "ai_systems"),
                             ("next_review_date", "review_schedule"), ("last_review_date", "review_schedule"),
                             ("opened_date", "incidents"), ("closed_date", "incidents"),
                             ("assessment_date", "vendor_risk_assessments")]:
        if table in silver and date_col in silver[table].columns:
            silver[table][date_col] = pd.to_datetime(silver[table][date_col], errors="coerce")

    # referential-integrity flags — kept as boolean columns rather than dropped rows,
    # so orphaned records remain visible for stewardship and DQ reporting.
    valid_bu = set(silver["business_units"].business_unit_id)
    valid_owner = set(silver["owners"].owner_id)
    valid_system = set(silver["ai_systems"].system_id)
    valid_use_case = set(silver["ai_use_cases"].use_case_id)
    valid_vendor = set(silver["vendors"].vendor_id)

    silver["ai_use_cases"]["business_unit_valid"] = silver["ai_use_cases"].business_unit_id.isin(valid_bu)
    silver["ai_use_cases"]["owner_present"] = silver["ai_use_cases"].owner_id.notna() & silver["ai_use_cases"].owner_id.isin(valid_owner)
    silver["ai_use_cases"]["system_valid"] = silver["ai_use_cases"].system_id.isin(valid_system)
    silver["control_assessments"]["use_case_valid"] = silver["control_assessments"].use_case_id.isin(valid_use_case)
    silver["vendor_risk_assessments"]["vendor_valid"] = silver["vendor_risk_assessments"].vendor_id.isin(valid_vendor)
    silver["incidents"]["use_case_valid"] = silver["incidents"].use_case_id.isin(valid_use_case)
    silver["incidents"]["closed_without_date"] = silver["incidents"].incident_status.eq("Closed") & silver["incidents"].closed_date.isna()
    return silver


def run_data_quality(silver: dict[str, pd.DataFrame], rules_path: Path) -> pd.DataFrame:
    rules = load_yaml(rules_path)["rules"]
    results = []
    for r in rules:
        table = silver.get(r["table"])
        pass_rate = None
        if table is None or table.empty:
            pass_rate = 0.0
        elif r["expectation"] == "unique_and_not_null":
            col = table[r["field"]]
            pass_rate = float((col.notna() & ~col.duplicated(keep=False)).mean())
        elif r["expectation"] == "not_null":
            pass_rate = float(table[r["field"]].notna().mean())
        elif r["expectation"].startswith("valid_enum"):
            allowed = r["expectation"].split("(", 1)[1].rstrip(")").split(",")
            allowed = [a if a != "null" else None for a in allowed]
            pass_rate = float(table[r["field"]].isin(allowed).mean())
        elif r["expectation"].startswith("foreign_key"):
            ref_table = r["expectation"].split("(")[1].split(".")[0]
            col = {"ai_use_cases": "use_case_valid", "vendors": "vendor_valid"}.get(ref_table)
            pass_rate = float(table[col].mean()) if col and col in table.columns else float(table[r["field"]].notna().mean())
        else:
            pass_rate = float(table[r["field"]].notna().mean())
        status = "Pass" if pass_rate >= r["threshold"] else ("Fail" if pass_rate < r["threshold"] - 0.05 else "Warning")
        results.append({"rule_id": r["id"], "table": r["table"], "field": r["field"], "expectation": r["expectation"],
                         "severity": r["severity"], "owner": r["owner"], "pass_rate": round(pass_rate, 4),
                         "threshold": r["threshold"], "status": status})
    return pd.DataFrame(results)


def write_silver(con: duckdb.DuckDBPyConnection, silver: dict[str, pd.DataFrame]) -> None:
    con.execute("create schema if not exists silver")
    for name, frame in silver.items():
        con.register("df_tmp", frame)
        con.execute(f"create or replace table silver.{name} as select * from df_tmp")
        con.unregister("df_tmp")


def run(root: Path = ROOT) -> pd.DataFrame:
    con = duckdb.connect(str(root / "data/processed/governance_register.duckdb"))
    frames = load_bronze_frames(con)
    silver = conform(frames)
    write_silver(con, silver)
    dq = run_data_quality(silver, root / "governance/data_quality_rules.yml")
    out_dir = root / "powerbi/data"
    out_dir.mkdir(parents=True, exist_ok=True)
    dq.to_csv(out_dir / "data_quality_results.csv", index=False)
    con.close()
    LOG.info("Silver layer built. Overall DQ pass rate: %.1f%%", dq.pass_rate.mean() * 100)
    return dq


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
