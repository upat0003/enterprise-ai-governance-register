"""End-to-end orchestrator: synthetic data → bronze → silver → gold → governance-assist
outputs → Power BI-ready exports.

    python -m python.run_pipeline --use-cases 260

Designed to run identically in a laptop dev-mode (`--use-cases 40`, the default
`dev_mode_use_cases` in `configs/monitoring.yml`) and at the default portfolio
size used for the packaged screenshots and sample data. Every step is a plain
function import from the `python/` package so it can also be exercised
independently in notebooks or unit tests.
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import duckdb

from python.features import risk_features
from python.governance import access_control_checker, audit_trail
from python.ingestion import generate_synthetic_data as gen
from python.ingestion import load_bronze
from python.models import (
    control_recommender,
    documentation_gap_detector,
    governance_summary_generator,
    model_card_summarizer,
    policy_compliance_checker,
    review_scheduler,
    risk_classifier,
    risk_text_extractor,
)
from python.monitoring import model_monitoring_metrics, portfolio_kpi_monitor
from python.transformation import build_gold, build_silver
from python.utils import ROOT, ensure_dir, governance_policy, monitoring_policy, setup_logging

LOG = logging.getLogger("ai_governance.pipeline")


def run(n_use_cases: int, seed: int, root: Path = ROOT) -> dict:
    setup_logging()
    policy = governance_policy()
    mon_policy = monitoring_policy()

    LOG.info("Step 1/8 — generating synthetic register (%s use cases, seed=%s)", n_use_cases, seed)
    data = gen.generate_register(n_use_cases, seed)
    gen.write_raw(data, root / "data/raw", root / "data/reference")

    duckdb_path = ensure_dir(root / "data/processed") / "governance_register.duckdb"
    con = duckdb.connect(str(duckdb_path))

    LOG.info("Step 2/8 — loading bronze")
    load_bronze.load(con, root / "data/raw", root / "data/reference")

    LOG.info("Step 3/8 — building silver and scoring data quality")
    frames = build_silver.load_bronze_frames(con)
    silver = build_silver.conform(frames)
    build_silver.write_silver(con, silver)
    dq_results = build_silver.run_data_quality(silver, root / "governance/data_quality_rules.yml")

    LOG.info("Step 4/8 — feature engineering and risk classification")
    features = risk_features.build_features(silver["ai_use_cases"], policy)
    classified = risk_classifier.classify(silver["ai_use_cases"], features, policy)
    classifier_eval = risk_classifier.evaluate_against_manual_review(classified)

    LOG.info("Step 5/8 — governance-assist logic: controls, documentation, reviews, compliance")
    recommendations = control_recommender.recommend(classified, silver["control_library"], silver["control_assessments"])
    doc_gaps = documentation_gap_detector.detect_gaps(classified, silver["control_assessments"], policy)
    doc_summary = documentation_gap_detector.portfolio_summary(doc_gaps)
    review_eval = review_scheduler.evaluate(classified, silver["review_schedule"])
    review_summary = review_scheduler.portfolio_summary(review_eval)
    compliance = policy_compliance_checker.check(classified, doc_gaps, silver["approvals"], silver["human_oversight"])
    compliance_summary = policy_compliance_checker.portfolio_summary(compliance)
    risk_signals = risk_text_extractor.extract(silver["ai_use_cases"])
    model_cards = model_card_summarizer.summarise(silver["ai_systems"], classified, silver["incidents"])
    access_checks = access_control_checker.check(silver["use_case_datasets"], silver["datasets"], silver["control_assessments"])
    access_summary = access_control_checker.summary(access_checks)
    trail = audit_trail.build_trail(silver["approvals"], silver["exceptions"], silver["control_assessments"])

    LOG.info("Step 6/8 — model monitoring and portfolio KPI scoring")
    monitored = model_monitoring_metrics.score(silver["monitoring_results"], silver["ai_systems"], mon_policy)
    monitored_latest = model_monitoring_metrics.latest_snapshot(monitored)
    kpis = governance_summary_generator.build_kpis(
        silver["ai_use_cases"], silver["ai_systems"], classified, doc_summary, review_summary, compliance_summary,
        silver["incidents"], policy,
    )
    narrative = governance_summary_generator.build_narrative(kpis)
    alerts = portfolio_kpi_monitor.build_alerts(kpis, review_eval, mon_policy)
    scorecard = portfolio_kpi_monitor.kpi_scorecard(kpis)

    LOG.info("Step 7/8 — assembling gold layer and the consolidated use-case register")
    register = (
        classified
        .merge(doc_gaps.drop(columns=["risk_tier", "requires_human_validation"]), on="use_case_id", how="left")
        .merge(review_eval[["use_case_id", "next_review_date", "last_review_date", "days_overdue", "never_scheduled", "review_urgency", "is_overdue"]], on="use_case_id", how="left")
        .merge(compliance.drop(columns=["risk_tier", "requires_human_validation", "documentation_complete"]), on="use_case_id", how="left")
        .merge(risk_signals.drop(columns=["requires_human_validation"]), on="use_case_id", how="left")
    )
    build_gold.build(con, silver, register)
    con.close()

    LOG.info("Step 8/8 — writing Power BI exports and run summary")
    pbi = ensure_dir(root / "powerbi/data")
    register.to_csv(pbi / "fact_use_case_register.csv", index=False)
    silver["ai_systems"].to_csv(pbi / "dim_system.csv", index=False)
    silver["business_units"].to_csv(pbi / "dim_business_unit.csv", index=False)
    silver["owners"].to_csv(pbi / "dim_owner.csv", index=False)
    silver["vendors"].to_csv(pbi / "dim_vendor.csv", index=False)
    silver["datasets"].to_csv(pbi / "dim_dataset.csv", index=False)
    silver["control_library"].to_csv(pbi / "dim_control.csv", index=False)
    silver["control_assessments"].to_csv(pbi / "fact_control_assessment.csv", index=False)
    recommendations.to_csv(pbi / "control_recommendations.csv", index=False)
    silver["approvals"].to_csv(pbi / "fact_approval.csv", index=False)
    silver["incidents"].to_csv(pbi / "fact_incident.csv", index=False)
    silver["exceptions"].to_csv(pbi / "fact_exception.csv", index=False)
    silver["vendor_risk_assessments"].to_csv(pbi / "fact_vendor_risk_assessment.csv", index=False)
    silver["use_case_datasets"].to_csv(pbi / "bridge_use_case_dataset.csv", index=False)
    silver["impacted_stakeholders"].to_csv(pbi / "bridge_impacted_stakeholder.csv", index=False)
    silver["human_oversight"].to_csv(pbi / "fact_human_oversight.csv", index=False)
    monitored.to_csv(pbi / "fact_monitoring_timeseries.csv", index=False)
    monitored_latest.to_csv(pbi / "fact_monitoring_latest.csv", index=False)
    model_cards.to_csv(pbi / "model_card_summaries.csv", index=False)
    access_checks.to_csv(pbi / "access_control_exceptions.csv", index=False)
    trail.to_csv(pbi / "audit_trail.csv", index=False)
    alerts.to_csv(pbi / "governance_alerts.csv", index=False)
    scorecard.to_csv(pbi / "kpi_scorecard.csv", index=False)
    dq_results.to_csv(pbi / "data_quality_results.csv", index=False)

    run_summary = {
        "run": {"use_cases": n_use_cases, "seed": seed},
        "kpis": kpis,
        "classifier_evaluation": classifier_eval,
        "documentation_gap_summary": doc_summary,
        "review_summary": review_summary,
        "compliance_summary": compliance_summary,
        "access_control_summary": access_summary,
        "data_quality_overall_pass_rate": round(float(dq_results.pass_rate.mean()), 4),
        "narrative": narrative,
        "alerts_raised": len(alerts),
    }
    ensure_dir(root / "artifacts")
    (root / "artifacts/run_summary.json").write_text(json.dumps(run_summary, indent=2, default=str))
    audit_trail.append_run_log(root, {"use_cases": n_use_cases, "seed": seed, "alerts_raised": len(alerts),
                                       "classifier_accuracy": classifier_eval.get("accuracy")})
    LOG.info("Pipeline complete. %s use cases, %s systems, classifier accuracy vs manual review: %s",
              n_use_cases, len(silver["ai_systems"]), classifier_eval.get("accuracy"))
    return run_summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the enterprise AI governance register pipeline.")
    parser.add_argument("--use-cases", type=int, default=260)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--dev-mode", action="store_true", help="Use a small (40 use case) dataset for fast local iteration.")
    args = parser.parse_args()
    n = 40 if args.dev_mode else args.use_cases
    summary = run(n, args.seed)
    print(json.dumps(summary["kpis"], indent=2, default=str))
