"""Assemble a single chronological audit trail from the register's governance events.

Consolidates approvals, exceptions and control assessments into one append-only,
timestamp-ordered ledger. In production this would be a genuinely immutable
store (e.g. an append-only Fabric table with row-level lineage); locally it is
written as a CSV and, on each pipeline run, appended to a JSON Lines log so
repeated runs leave a visible history rather than overwriting evidence.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def build_trail(approvals: pd.DataFrame, exceptions: pd.DataFrame, control_assessments: pd.DataFrame) -> pd.DataFrame:
    events = []
    for r in approvals.itertuples():
        if pd.notna(r.decision_date):
            events.append({"event_date": r.decision_date, "event_type": "Approval decision", "use_case_id": r.use_case_id,
                            "actor_id": r.approver_id, "detail": f"{r.approval_stage}: {r.decision}"})
    for r in exceptions.itertuples():
        events.append({"event_date": r.expiry_date, "event_type": "Exception recorded", "use_case_id": r.use_case_id,
                        "actor_id": r.approved_by, "detail": f"{r.exception_type} ({r.exception_status})"})
    for r in control_assessments.itertuples():
        if pd.notna(r.assessed_date):
            events.append({"event_date": r.assessed_date, "event_type": "Control assessment", "use_case_id": r.use_case_id,
                            "actor_id": r.assessed_by, "detail": f"{r.control_id}: {r.assessment_status}"})
    trail = pd.DataFrame(events)
    trail["event_date"] = pd.to_datetime(trail["event_date"], errors="coerce")
    return trail.sort_values("event_date").reset_index(drop=True)


def append_run_log(root: Path, run_metadata: dict) -> None:
    log_path = root / "artifacts" / "pipeline_run_log.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"logged_at": datetime.now(timezone.utc).isoformat(), **run_metadata}
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
