from datetime import date

from telescope_gtm.services.features import compute_company_features
from telescope_gtm.services.scoring import is_priority_candidate


def test_scoring_identifies_priority_construction_ai_company() -> None:
    company = {
        "category": "AI takeoff and estimating software",
        "vertical": "Construction technology",
        "buyer": "commercial general contractors",
        "description": "AI copilot for construction estimating workflows",
        "hq_country": "USA",
        "stage": "seed",
        "website_url": "https://beamdraft.ai",
        "employee_count": 18,
        "mutual_connections": 3,
    }
    signals = [
        {
            "signal_type": "launch",
            "title": "Launched bid leveling workspace",
            "summary": "AI-assisted bid leveling for estimating teams",
            "signal_date": "2026-06-10",
            "strength": 0.92,
        },
        {
            "signal_type": "hiring",
            "title": "Hiring first sales engineer",
            "summary": "Sales engineering role for construction workflows",
            "signal_date": "2026-06-12",
            "strength": 0.88,
        },
    ]

    features = compute_company_features(company, signals, evidence_count=2, as_of=date(2026, 6, 16))

    assert features.sub_niche == "takeoff and estimating"
    assert features.priority_score >= 80
    assert is_priority_candidate(features)
