from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RawFounder:
    name: str
    title: str
    linkedin_url: str | None
    background: str
    evidence_url: str | None


@dataclass(frozen=True)
class RawSignal:
    signal_type: str
    title: str
    summary: str
    signal_date: str
    strength: float
    source: str
    evidence_url: str


@dataclass(frozen=True)
class RawCompany:
    name: str
    website_url: str
    category: str
    vertical: str
    buyer: str
    hq_country: str
    hq_region: str
    founded_year: int | None
    employee_count: int | None
    stage: str
    description: str
    source: str
    mutual_connections: int = 0
    founders: list[RawFounder] = field(default_factory=list)
    signals: list[RawSignal] = field(default_factory=list)


@dataclass(frozen=True)
class CompanyFeatures:
    fit_score: float
    momentum_score: float
    timing_score: float
    relationship_score: float
    data_confidence: float
    priority_score: float
    sub_niche: str
    why_now: list[str]
    flags: list[str]
