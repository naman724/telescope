from __future__ import annotations

from telescope_gtm.models import CompanyFeatures


def is_priority_candidate(features: CompanyFeatures) -> bool:
    return (
        features.priority_score >= 80
        and features.timing_score >= 55
        and features.data_confidence >= 65
    )


def score_label(score: float) -> str:
    if score >= 88:
        return "Partner-ready"
    if score >= 80:
        return "Research now"
    if score >= 70:
        return "Monitor"
    return "Backlog"
