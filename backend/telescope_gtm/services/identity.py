from __future__ import annotations

from telescope_gtm.models import RawCompany
from telescope_gtm.utils import normalize_domain, stable_id


def company_id_for(company: RawCompany) -> str:
    domain = normalize_domain(company.website_url)
    return stable_id("company", domain or company.name)


def dedupe_companies(companies: list[RawCompany]) -> list[RawCompany]:
    seen: set[str] = set()
    deduped: list[RawCompany] = []
    for company in companies:
        domain = normalize_domain(company.website_url)
        key = domain or company.name.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(company)
    return deduped
