from __future__ import annotations


PARTNER_BY_NICHE = {
    "field operations": "Operating Partner",
    "takeoff and estimating": "Vertical SaaS Partner",
    "scheduling": "Growth Partner",
    "bim and vdc": "Infrastructure Software Partner",
    "safety": "Vertical SaaS Partner",
    "procurement": "Marketplace Partner",
    "payments": "Fintech Partner",
    "labor": "Future of Work Partner",
    "equipment": "Industrial Software Partner",
    "materials": "Industrial Software Partner",
    "ai copilots": "AI Partner",
}


def assign_partner(sub_niche: str) -> str:
    return PARTNER_BY_NICHE.get(sub_niche, "Construction Thesis Partner")


def build_founder_brief(company: dict, founders: list[dict], features: dict, signals: list[dict]) -> str:
    founder_text = "; ".join(
        f"{founder['name']}, {founder['title']} ({founder['background']})"
        for founder in founders
    ) or "Founder data not yet enriched."
    signal_text = " ".join(signal["summary"] for signal in signals[:3])
    return (
        f"{company['name']} is a {company['stage']} {features['sub_niche']} company for "
        f"{company['buyer']}. Priority score {features['priority_score']}. "
        f"Founders: {founder_text}. Recent signals: {signal_text}"
    )


def build_outreach_draft(company: dict, founders: list[dict], features: dict, signals: list[dict]) -> str:
    founder_name = founders[0]["name"].split()[0] if founders else "there"
    why_now = features.get("why_now") or []
    signal_line = why_now[0] if why_now else signals[0]["title"] if signals else "your recent product momentum"
    return (
        f"Hi {founder_name},\n\n"
        f"I have been tracking software teams reshaping construction workflows, and {company['name']} stood out "
        f"because of {signal_line}. The wedge around {features['sub_niche']} maps closely to our thesis on "
        f"vertical software that reaches contractors before the category becomes obvious.\n\n"
        "Would be glad to compare notes on where the market is heading and learn what you are seeing from customers.\n\n"
        "Best,\nTelescope"
    )


def activation_reason(company: dict, features: dict) -> str:
    return (
        f"{features['sub_niche']} fit with score {features['priority_score']} and "
        f"{company.get('mutual_connections', 0)} mapped mutual connections."
    )
