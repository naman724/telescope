from __future__ import annotations

from datetime import date, datetime

from telescope_gtm.models import CompanyFeatures
from telescope_gtm.utils import clamp, normalize_text


SUB_NICHES = {
    "field operations": ["field", "foreman", "daily report", "jobsite", "rfi", "punch"],
    "takeoff and estimating": ["takeoff", "estimate", "estimating", "bid", "quantity"],
    "scheduling": ["schedule", "lookahead", "critical path", "delay"],
    "bim and vdc": ["bim", "vdc", "model coordination", "clash"],
    "safety": ["safety", "incident", "osha", "risk"],
    "procurement": ["procurement", "supplier", "materials", "purchase order"],
    "payments": ["payment", "pay app", "lien", "invoice", "subcontractor"],
    "labor": ["labor", "crew", "workforce", "staffing"],
    "equipment": ["equipment", "fleet", "rental", "telematics"],
    "materials": ["concrete", "steel", "lumber", "aggregate", "materials"],
    "ai copilots": ["ai", "copilot", "agent", "automation", "llm"],
}

FIT_KEYWORDS = [
    "construction",
    "contractor",
    "subcontractor",
    "jobsite",
    "builder",
    "bim",
    "field",
    "project manager",
    "estimating",
    "procurement",
]

SOFTWARE_KEYWORDS = ["software", "platform", "saas", "workflow", "automation", "ai", "copilot"]
TIMING_TYPES = {"hiring", "launch", "customer", "partnership", "pricing", "product", "regulatory"}


def compute_company_features(
    company: dict,
    signals: list[dict],
    evidence_count: int,
    as_of: date | None = None,
) -> CompanyFeatures:
    as_of = as_of or date.today()
    corpus = normalize_text(
        " ".join(
            [
                company.get("category", ""),
                company.get("vertical", ""),
                company.get("buyer", ""),
                company.get("description", ""),
                " ".join(signal.get("summary", "") for signal in signals),
                " ".join(signal.get("title", "") for signal in signals),
            ]
        )
    )

    sub_niche = classify_sub_niche(corpus)
    fit_score = score_fit(corpus, company)
    momentum_score = score_momentum(signals, as_of)
    timing_score = score_timing(signals, as_of)
    relationship_score = score_relationship(company)
    data_confidence = score_confidence(company, signals, evidence_count)
    priority_score = round(
        0.35 * fit_score
        + 0.25 * momentum_score
        + 0.20 * timing_score
        + 0.15 * relationship_score
        + 0.05 * data_confidence,
        1,
    )
    why_now = build_why_now(signals, as_of)
    flags = build_flags(company, corpus, signals)

    return CompanyFeatures(
        fit_score=round(fit_score, 1),
        momentum_score=round(momentum_score, 1),
        timing_score=round(timing_score, 1),
        relationship_score=round(relationship_score, 1),
        data_confidence=round(data_confidence, 1),
        priority_score=priority_score,
        sub_niche=sub_niche,
        why_now=why_now,
        flags=flags,
    )


def classify_sub_niche(corpus: str) -> str:
    scores = {
        niche: sum(1 for keyword in keywords if keyword in corpus)
        for niche, keywords in SUB_NICHES.items()
    }
    niche, score = max(scores.items(), key=lambda item: item[1])
    return niche if score > 0 else "construction software"


def score_fit(corpus: str, company: dict) -> float:
    score = 38.0
    score += 6 * sum(1 for keyword in FIT_KEYWORDS if keyword in corpus)
    score += 5 * sum(1 for keyword in SOFTWARE_KEYWORDS if keyword in corpus)
    if company.get("hq_country") == "USA":
        score += 8
    if company.get("stage", "").lower() in {"pre-seed", "seed", "bootstrapped", "unknown"}:
        score += 8
    return clamp(score)


def score_momentum(signals: list[dict], as_of: date) -> float:
    if not signals:
        return 25.0

    weighted = 0.0
    total_weight = 0.0
    for signal in signals:
        age = signal_age_days(signal.get("signal_date", ""), as_of)
        recency_weight = 1.0 if age <= 30 else 0.7 if age <= 90 else 0.35
        weighted += float(signal.get("strength", 0.0)) * 100 * recency_weight
        total_weight += recency_weight

    raw = weighted / max(total_weight, 1.0)
    hiring_boost = 8 if any(signal.get("signal_type") == "hiring" for signal in signals) else 0
    customer_boost = 7 if any(signal.get("signal_type") == "customer" for signal in signals) else 0
    return clamp(raw + hiring_boost + customer_boost)


def score_timing(signals: list[dict], as_of: date) -> float:
    score = 30.0
    for signal in signals:
        age = signal_age_days(signal.get("signal_date", ""), as_of)
        if age <= 14 and signal.get("signal_type") in TIMING_TYPES:
            score += 16 * float(signal.get("strength", 0.0))
        elif age <= 45:
            score += 8 * float(signal.get("strength", 0.0))
    funding_seen = any(signal.get("signal_type") == "funding" for signal in signals)
    if not funding_seen:
        score += 12
    return clamp(score)


def score_relationship(company: dict) -> float:
    mutuals = int(company.get("mutual_connections") or 0)
    return clamp(35 + mutuals * 15)


def score_confidence(company: dict, signals: list[dict], evidence_count: int) -> float:
    filled = sum(
        1
        for key in ["website_url", "category", "vertical", "buyer", "description", "employee_count"]
        if company.get(key) not in {None, ""}
    )
    score = 25 + filled * 7 + min(len(signals), 5) * 5 + min(evidence_count, 5) * 3
    return clamp(score)


def build_why_now(signals: list[dict], as_of: date) -> list[str]:
    ranked = sorted(
        signals,
        key=lambda signal: (
            signal_age_days(signal.get("signal_date", ""), as_of),
            -float(signal.get("strength", 0.0)),
        ),
    )
    why_now = []
    for signal in ranked[:3]:
        age = signal_age_days(signal.get("signal_date", ""), as_of)
        why_now.append(f"{signal.get('title')} ({age} days ago)")
    return why_now


def build_flags(company: dict, corpus: str, signals: list[dict]) -> list[str]:
    flags: list[str] = []
    if "ai" in corpus or "copilot" in corpus:
        flags.append("AI workflow angle")
    if company.get("stage", "").lower() in {"pre-seed", "seed", "bootstrapped"}:
        flags.append("Before obvious growth round")
    if any(signal.get("signal_type") == "hiring" for signal in signals):
        flags.append("Hiring into demand")
    if any(signal.get("signal_type") == "customer" for signal in signals):
        flags.append("Customer proof emerging")
    return flags


def signal_age_days(raw_date: str, as_of: date) -> int:
    try:
        parsed = datetime.strptime(raw_date, "%Y-%m-%d").date()
    except ValueError:
        return 999
    return max(0, (as_of - parsed).days)
