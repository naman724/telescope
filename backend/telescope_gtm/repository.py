from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from telescope_gtm.db import dumps_json, init_db, row_to_dict, rows_to_dicts, session
from telescope_gtm.models import RawCompany
from telescope_gtm.services.activation import (
    activation_reason,
    assign_partner,
    build_founder_brief,
    build_outreach_draft,
)
from telescope_gtm.services.identity import company_id_for
from telescope_gtm.utils import normalize_domain, stable_id


def upsert_raw_companies(companies: list[RawCompany]) -> dict[str, int]:
    init_db()
    company_count = 0
    signal_count = 0
    with session() as conn:
        for company in companies:
            company_id = company_id_for(company)
            root_domain = normalize_domain(company.website_url)
            conn.execute(
                """
                INSERT INTO companies (
                  id, name, root_domain, website_url, category, vertical, buyer,
                  hq_country, hq_region, founded_year, employee_count, stage,
                  description, source, mutual_connections, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(root_domain) DO UPDATE SET
                  name=excluded.name,
                  website_url=excluded.website_url,
                  category=excluded.category,
                  vertical=excluded.vertical,
                  buyer=excluded.buyer,
                  hq_country=excluded.hq_country,
                  hq_region=excluded.hq_region,
                  founded_year=excluded.founded_year,
                  employee_count=excluded.employee_count,
                  stage=excluded.stage,
                  description=excluded.description,
                  source=excluded.source,
                  mutual_connections=excluded.mutual_connections,
                  updated_at=CURRENT_TIMESTAMP
                """,
                (
                    company_id,
                    company.name,
                    root_domain,
                    company.website_url,
                    company.category,
                    company.vertical,
                    company.buyer,
                    company.hq_country,
                    company.hq_region,
                    company.founded_year,
                    company.employee_count,
                    company.stage,
                    company.description,
                    company.source,
                    company.mutual_connections,
                ),
            )
            company_count += 1

            for founder in company.founders:
                founder_id = stable_id("founder", company_id, founder.linkedin_url or founder.name)
                conn.execute(
                    """
                    INSERT INTO founders (id, company_id, name, title, linkedin_url, background, evidence_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                      name=excluded.name,
                      title=excluded.title,
                      linkedin_url=excluded.linkedin_url,
                      background=excluded.background,
                      evidence_url=excluded.evidence_url
                    """,
                    (
                        founder_id,
                        company_id,
                        founder.name,
                        founder.title,
                        founder.linkedin_url,
                        founder.background,
                        founder.evidence_url,
                    ),
                )

            for signal in company.signals:
                signal_id = stable_id("signal", company_id, signal.signal_type, signal.title, signal.signal_date)
                conn.execute(
                    """
                    INSERT INTO signals (
                      id, company_id, signal_type, title, summary, signal_date,
                      strength, source, evidence_url
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                      summary=excluded.summary,
                      strength=excluded.strength,
                      source=excluded.source,
                      evidence_url=excluded.evidence_url
                    """,
                    (
                        signal_id,
                        company_id,
                        signal.signal_type,
                        signal.title,
                        signal.summary,
                        signal.signal_date,
                        signal.strength,
                        signal.source,
                        signal.evidence_url,
                    ),
                )
                evidence_id = stable_id("evidence", company_id, signal.evidence_url)
                conn.execute(
                    """
                    INSERT INTO evidence (id, company_id, label, url, source, confidence)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                      label=excluded.label,
                      source=excluded.source,
                      confidence=excluded.confidence
                    """,
                    (
                        evidence_id,
                        company_id,
                        signal.title,
                        signal.evidence_url,
                        signal.source,
                        min(max(signal.strength, 0.0), 1.0),
                    ),
                )
                signal_count += 1

    return {"companies_loaded": company_count, "signals_loaded": signal_count}


def get_company_rows() -> list[dict[str, Any]]:
    init_db()
    with session() as conn:
        return rows_to_dicts(conn.execute("SELECT * FROM companies ORDER BY name"))


def get_signals(company_id: str) -> list[dict[str, Any]]:
    with session() as conn:
        return rows_to_dicts(
            conn.execute(
                "SELECT * FROM signals WHERE company_id = ? ORDER BY signal_date DESC, strength DESC",
                (company_id,),
            )
        )


def get_founders(company_id: str) -> list[dict[str, Any]]:
    with session() as conn:
        return rows_to_dicts(
            conn.execute("SELECT * FROM founders WHERE company_id = ? ORDER BY name", (company_id,))
        )


def get_evidence(company_id: str) -> list[dict[str, Any]]:
    with session() as conn:
        return rows_to_dicts(
            conn.execute(
                "SELECT * FROM evidence WHERE company_id = ? ORDER BY observed_at DESC",
                (company_id,),
            )
        )


def get_evidence_count(company_id: str) -> int:
    with session() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM evidence WHERE company_id = ?", (company_id,)).fetchone()
        return int(row["count"])


def upsert_features(company_id: str, feature_date: str, features: Any) -> None:
    payload = {
        "fit_score": features.fit_score,
        "momentum_score": features.momentum_score,
        "timing_score": features.timing_score,
        "relationship_score": features.relationship_score,
        "data_confidence": features.data_confidence,
        "priority_score": features.priority_score,
        "sub_niche": features.sub_niche,
        "why_now": features.why_now,
        "flags": features.flags,
    }
    with session() as conn:
        conn.execute(
            """
            INSERT INTO company_features_daily (
              id, company_id, feature_date, fit_score, momentum_score, timing_score,
              relationship_score, data_confidence, priority_score, sub_niche,
              why_now_json, flags_json, feature_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(company_id, feature_date) DO UPDATE SET
              fit_score=excluded.fit_score,
              momentum_score=excluded.momentum_score,
              timing_score=excluded.timing_score,
              relationship_score=excluded.relationship_score,
              data_confidence=excluded.data_confidence,
              priority_score=excluded.priority_score,
              sub_niche=excluded.sub_niche,
              why_now_json=excluded.why_now_json,
              flags_json=excluded.flags_json,
              feature_json=excluded.feature_json
            """,
            (
                stable_id("features", company_id, feature_date),
                company_id,
                feature_date,
                features.fit_score,
                features.momentum_score,
                features.timing_score,
                features.relationship_score,
                features.data_confidence,
                features.priority_score,
                features.sub_niche,
                dumps_json(features.why_now),
                dumps_json(features.flags),
                dumps_json(payload),
            ),
        )


def latest_feature_rows() -> list[dict[str, Any]]:
    init_db()
    with session() as conn:
        rows = conn.execute(
            """
            SELECT c.*, f.feature_date, f.fit_score, f.momentum_score, f.timing_score,
                   f.relationship_score, f.data_confidence, f.priority_score,
                   f.sub_niche, f.why_now_json, f.flags_json, f.feature_json
            FROM companies c
            JOIN company_features_daily f ON f.company_id = c.id
            WHERE f.feature_date = (
              SELECT MAX(feature_date) FROM company_features_daily f2 WHERE f2.company_id = c.id
            )
            ORDER BY f.priority_score DESC
            """
        ).fetchall()
    return [_inflate_feature_row(dict(row)) for row in rows]


def _inflate_feature_row(row: dict[str, Any]) -> dict[str, Any]:
    row["why_now"] = json.loads(row.pop("why_now_json", "[]"))
    row["flags"] = json.loads(row.pop("flags_json", "[]"))
    row["features"] = json.loads(row.pop("feature_json", "{}"))
    return row


def create_activation_item(company: dict, features: dict) -> None:
    founders = get_founders(company["id"])
    signals = get_signals(company["id"])
    item_id = stable_id("activation", company["id"])
    with session() as conn:
        conn.execute(
            """
            INSERT INTO activation_items (
              id, company_id, score, status, assigned_partner, reason,
              outreach_draft, founder_brief, updated_at
            )
            VALUES (?, ?, ?, 'queued', ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(company_id, status) DO UPDATE SET
              score=excluded.score,
              assigned_partner=excluded.assigned_partner,
              reason=excluded.reason,
              outreach_draft=excluded.outreach_draft,
              founder_brief=excluded.founder_brief,
              updated_at=CURRENT_TIMESTAMP
            """,
            (
                item_id,
                company["id"],
                features["priority_score"],
                assign_partner(features["sub_niche"]),
                activation_reason(company, features),
                build_outreach_draft(company, founders, features, signals),
                build_founder_brief(company, founders, features, signals),
            ),
        )


def has_partner_decision(company_id: str) -> bool:
    with session() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM activation_items
            WHERE company_id = ? AND status IN ('accepted', 'rejected', 'snoozed')
            """,
            (company_id,),
        ).fetchone()
    return int(row["count"]) > 0


def list_companies(search: str | None = None, niche: str | None = None, min_score: float | None = None) -> list[dict]:
    rows = latest_feature_rows()
    filtered = []
    for row in rows:
        if search:
            needle = search.lower()
            haystack = " ".join([row["name"], row["description"], row["buyer"], row["sub_niche"]]).lower()
            if needle not in haystack:
                continue
        if niche and row["sub_niche"] != niche:
            continue
        if min_score is not None and row["priority_score"] < min_score:
            continue
        filtered.append(row)
    return filtered


def get_company_detail(company_id: str) -> dict[str, Any] | None:
    company = next((row for row in latest_feature_rows() if row["id"] == company_id), None)
    if not company:
        return None
    company["founders"] = get_founders(company_id)
    company["signals"] = get_signals(company_id)
    company["evidence"] = get_evidence(company_id)
    company["activation"] = get_activation_for_company(company_id)
    company["feedback"] = get_feedback(company_id)
    return company


def get_activation_items() -> list[dict[str, Any]]:
    init_db()
    with session() as conn:
        rows = conn.execute(
            """
            SELECT a.*, c.name, c.website_url, c.buyer, c.stage, f.sub_niche
            FROM activation_items a
            JOIN companies c ON c.id = a.company_id
            LEFT JOIN company_features_daily f ON f.company_id = c.id
            WHERE f.feature_date = (
              SELECT MAX(feature_date) FROM company_features_daily f2 WHERE f2.company_id = c.id
            )
            AND a.status = 'queued'
            ORDER BY a.score DESC, a.updated_at DESC
            """
        ).fetchall()
    return rows_to_dicts(rows)


def get_activation_for_company(company_id: str) -> dict[str, Any] | None:
    with session() as conn:
        row = conn.execute(
            "SELECT * FROM activation_items WHERE company_id = ? ORDER BY updated_at DESC LIMIT 1",
            (company_id,),
        ).fetchone()
    return row_to_dict(row)


def write_feedback(company_id: str, action: str, note: str, actor: str) -> dict[str, Any]:
    feedback_id = stable_id("feedback", company_id, action, note, actor, datetime.now(timezone.utc).isoformat())
    with session() as conn:
        conn.execute(
            """
            INSERT INTO partner_feedback (id, company_id, action, note, actor)
            VALUES (?, ?, ?, ?, ?)
            """,
            (feedback_id, company_id, action, note, actor),
        )
        if action in {"accepted", "rejected", "snoozed"}:
            conn.execute(
                """
                UPDATE activation_items
                SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE company_id = ? AND status = 'queued'
                """,
                (action, company_id),
            )
        row = conn.execute("SELECT * FROM partner_feedback WHERE id = ?", (feedback_id,)).fetchone()
    return row_to_dict(row) or {}


def get_feedback(company_id: str) -> list[dict[str, Any]]:
    with session() as conn:
        return rows_to_dicts(
            conn.execute(
                "SELECT * FROM partner_feedback WHERE company_id = ? ORDER BY created_at DESC",
                (company_id,),
            )
        )


def start_run(run_id: str, source: str, companies_seen: int) -> None:
    init_db()
    with session() as conn:
        conn.execute(
            """
            INSERT INTO pipeline_runs (id, started_at, status, source, companies_seen, message)
            VALUES (?, CURRENT_TIMESTAMP, 'running', ?, ?, 'Pipeline started')
            """,
            (run_id, source, companies_seen),
        )


def finish_run(run_id: str, status: str, loaded: dict[str, int], message: str) -> None:
    with session() as conn:
        conn.execute(
            """
            UPDATE pipeline_runs
            SET status = ?, finished_at = CURRENT_TIMESTAMP,
                companies_loaded = ?, signals_loaded = ?, message = ?
            WHERE id = ?
            """,
            (
                status,
                loaded.get("companies_loaded", 0),
                loaded.get("signals_loaded", 0),
                message,
                run_id,
            ),
        )


def latest_run() -> dict[str, Any] | None:
    init_db()
    with session() as conn:
        row = conn.execute(
            "SELECT * FROM pipeline_runs ORDER BY started_at DESC LIMIT 1"
        ).fetchone()
    return row_to_dict(row)


def company_count() -> int:
    init_db()
    with session() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM companies").fetchone()
    return int(row["count"])
