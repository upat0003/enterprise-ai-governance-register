"""Build the star-schema gold layer: dimensions, the use-case fact, and supporting facts.

`dim_use_case` doubles as the wide fact-ish register (one row per use case with
its risk tier, feature scores, documentation and compliance status) because
that is the natural grain the Power BI report filters against; true fact
tables (control assessments, reviews, incidents, monitoring) stay at their own
grain and join back to it through `use_case_id` / `system_id`.
"""
from __future__ import annotations

import duckdb
import pandas as pd


def build(con: duckdb.DuckDBPyConnection, silver: dict[str, pd.DataFrame], register: pd.DataFrame) -> None:
    con.execute("create schema if not exists gold")

    def put(name: str, frame: pd.DataFrame) -> None:
        con.register("df_tmp", frame)
        con.execute(f"create or replace table gold.{name} as select * from df_tmp")
        con.unregister("df_tmp")

    put("dim_business_unit", silver["business_units"])
    put("dim_owner", silver["owners"])
    put("dim_vendor", silver["vendors"])
    put("dim_system", silver["ai_systems"])
    put("dim_dataset", silver["datasets"])
    put("dim_control", silver["control_library"])
    put("fact_use_case_register", register)
    put("fact_control_assessment", silver["control_assessments"])
    put("fact_approval", silver["approvals"])
    put("fact_review_schedule", silver["review_schedule"])
    put("fact_incident", silver["incidents"])
    put("fact_monitoring", silver["monitoring_results"])
    put("fact_vendor_risk_assessment", silver["vendor_risk_assessments"])
    put("fact_exception", silver["exceptions"])
    put("bridge_use_case_dataset", silver["use_case_datasets"])
    put("bridge_impacted_stakeholder", silver["impacted_stakeholders"])
    put("fact_human_oversight", silver["human_oversight"])
