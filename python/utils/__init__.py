"""Shared filesystem, config and logging helpers used across the governance pipeline."""
from __future__ import annotations

import logging
import logging.config
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"


def load_yaml(path: Path | str) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def ensure_dir(path: Path | str) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def setup_logging(name: str = "ai_governance") -> logging.Logger:
    cfg_path = CONFIGS / "logging.yml"
    ensure_dir(ROOT / "artifacts")
    if cfg_path.exists():
        cfg = load_yaml(cfg_path)
        try:
            logging.config.dictConfig(cfg)
        except Exception:
            logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    else:
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(name)


def governance_policy() -> dict:
    return load_yaml(CONFIGS / "governance_policy.yml")


def monitoring_policy() -> dict:
    return load_yaml(CONFIGS / "monitoring.yml")
