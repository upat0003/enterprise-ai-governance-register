"""Score AI system operational monitoring metrics against documented thresholds.

Applies warning/critical thresholds from `configs/monitoring.yml` to the weekly
metric series produced by the synthetic generator, and reduces it to a
per-system latest snapshot plus a trend direction — the two things the "Model
Monitoring" dashboard page and any real alerting job need.
"""
from __future__ import annotations

import pandas as pd

HIGHER_IS_WORSE = {"prediction_drift_psi", "latency_ms", "override_rate_pct"}
HIGHER_IS_BETTER = {"accuracy", "availability_pct"}

THRESHOLD_KEYS = {
    "accuracy": ("accuracy_drop_pct_warning", "accuracy_drop_pct_critical"),
    "prediction_drift_psi": ("prediction_drift_psi_warning", "prediction_drift_psi_critical"),
    "availability_pct": ("availability_pct_warning", "availability_pct_critical"),
    "latency_ms": ("latency_ms_warning", "latency_ms_critical"),
    "override_rate_pct": ("override_rate_pct_warning", "override_rate_pct_critical"),
}


def _status_for_metric(metric_name: str, value: float, baseline: float | None, thresholds: dict) -> str:
    warn_key, crit_key = THRESHOLD_KEYS[metric_name]
    if metric_name == "accuracy":
        if baseline is None or baseline == 0:
            return "Healthy"
        drop_pct = (baseline - value) / baseline * 100
        if drop_pct >= thresholds[crit_key]:
            return "Critical"
        if drop_pct >= thresholds[warn_key]:
            return "Warning"
        return "Healthy"
    if metric_name in HIGHER_IS_WORSE:
        if value >= thresholds[crit_key]:
            return "Critical"
        if value >= thresholds[warn_key]:
            return "Warning"
        return "Healthy"
    if metric_name == "availability_pct":
        if value <= thresholds[crit_key]:
            return "Critical"
        if value <= thresholds[warn_key]:
            return "Warning"
        return "Healthy"
    return "Healthy"


def score(monitoring_results: pd.DataFrame, systems: pd.DataFrame, monitoring_policy: dict) -> pd.DataFrame:
    thresholds = monitoring_policy["model_monitoring_thresholds"]
    wide = monitoring_results.pivot_table(index=["system_id", "metric_date"], columns="metric_name", values="metric_value").reset_index()
    wide = wide.sort_values(["system_id", "metric_date"])
    baseline = wide.groupby("system_id")["accuracy"].transform("first")
    wide["accuracy_baseline"] = baseline

    rows = []
    for r in wide.itertuples():
        statuses = {}
        for metric in THRESHOLD_KEYS:
            val = getattr(r, metric, None)
            if val is None or pd.isna(val):
                continue
            baseline_val = r.accuracy_baseline if metric == "accuracy" else None
            statuses[metric] = _status_for_metric(metric, val, baseline_val, thresholds)
        overall = "Critical" if "Critical" in statuses.values() else ("Warning" if "Warning" in statuses.values() else "Healthy")
        rows.append({
            "system_id": r.system_id, "metric_date": r.metric_date, "accuracy": r.accuracy,
            "prediction_drift_psi": r.prediction_drift_psi, "availability_pct": r.availability_pct,
            "latency_ms": r.latency_ms, "override_rate_pct": r.override_rate_pct,
            "accuracy_status": statuses.get("accuracy", "Healthy"), "drift_status": statuses.get("prediction_drift_psi", "Healthy"),
            "availability_status": statuses.get("availability_pct", "Healthy"), "latency_status": statuses.get("latency_ms", "Healthy"),
            "override_status": statuses.get("override_rate_pct", "Healthy"), "overall_status": overall,
        })
    scored = pd.DataFrame(rows).merge(systems[["system_id", "system_name", "system_type"]], on="system_id", how="left")
    return scored


def latest_snapshot(scored: pd.DataFrame) -> pd.DataFrame:
    idx = scored.groupby("system_id").metric_date.idxmax()
    return scored.loc[idx].reset_index(drop=True)
