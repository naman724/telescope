from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable, Iterator

from .config import sqlite_path


SCHEMA = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS companies (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  root_domain TEXT NOT NULL UNIQUE,
  website_url TEXT NOT NULL,
  category TEXT NOT NULL,
  vertical TEXT NOT NULL,
  buyer TEXT NOT NULL,
  hq_country TEXT NOT NULL,
  hq_region TEXT NOT NULL,
  founded_year INTEGER,
  employee_count INTEGER,
  stage TEXT NOT NULL,
  description TEXT NOT NULL,
  source TEXT NOT NULL,
  mutual_connections INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS founders (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL,
  name TEXT NOT NULL,
  title TEXT NOT NULL,
  linkedin_url TEXT,
  background TEXT NOT NULL,
  evidence_url TEXT,
  FOREIGN KEY(company_id) REFERENCES companies(id)
);

CREATE TABLE IF NOT EXISTS signals (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL,
  signal_type TEXT NOT NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  signal_date TEXT NOT NULL,
  strength REAL NOT NULL,
  source TEXT NOT NULL,
  evidence_url TEXT NOT NULL,
  FOREIGN KEY(company_id) REFERENCES companies(id)
);

CREATE TABLE IF NOT EXISTS evidence (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL,
  label TEXT NOT NULL,
  url TEXT NOT NULL,
  source TEXT NOT NULL,
  observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  confidence REAL NOT NULL,
  FOREIGN KEY(company_id) REFERENCES companies(id)
);

CREATE TABLE IF NOT EXISTS company_features_daily (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL,
  feature_date TEXT NOT NULL,
  fit_score REAL NOT NULL,
  momentum_score REAL NOT NULL,
  timing_score REAL NOT NULL,
  relationship_score REAL NOT NULL,
  data_confidence REAL NOT NULL,
  priority_score REAL NOT NULL,
  sub_niche TEXT NOT NULL,
  why_now_json TEXT NOT NULL,
  flags_json TEXT NOT NULL,
  feature_json TEXT NOT NULL,
  FOREIGN KEY(company_id) REFERENCES companies(id),
  UNIQUE(company_id, feature_date)
);

CREATE TABLE IF NOT EXISTS activation_items (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL,
  score REAL NOT NULL,
  status TEXT NOT NULL,
  assigned_partner TEXT NOT NULL,
  reason TEXT NOT NULL,
  outreach_draft TEXT NOT NULL,
  founder_brief TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(company_id) REFERENCES companies(id),
  UNIQUE(company_id, status)
);

CREATE TABLE IF NOT EXISTS partner_feedback (
  id TEXT PRIMARY KEY,
  company_id TEXT NOT NULL,
  action TEXT NOT NULL,
  note TEXT NOT NULL,
  actor TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(company_id) REFERENCES companies(id)
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
  id TEXT PRIMARY KEY,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  status TEXT NOT NULL,
  source TEXT NOT NULL,
  companies_seen INTEGER NOT NULL DEFAULT 0,
  companies_loaded INTEGER NOT NULL DEFAULT 0,
  signals_loaded INTEGER NOT NULL DEFAULT 0,
  message TEXT NOT NULL
);
"""


def connect(database_url: str | None = None) -> sqlite3.Connection:
    path: Path = sqlite_path(database_url)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def session(database_url: str | None = None) -> Iterator[sqlite3.Connection]:
    conn = connect(database_url)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(database_url: str | None = None) -> None:
    with session(database_url) as conn:
        conn.executescript(SCHEMA)


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


def rows_to_dicts(rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(row) for row in rows]


def loads_json(value: str) -> Any:
    return json.loads(value) if value else None


def dumps_json(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"), sort_keys=True)
