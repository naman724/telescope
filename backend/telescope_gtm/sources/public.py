from __future__ import annotations

import json
from importlib.resources import files

from telescope_gtm.models import RawCompany, RawFounder, RawSignal


class PublicSource:
    name = "public_seed"

    def fetch_companies(self) -> list[RawCompany]:
        fixture = files("telescope_gtm").joinpath("fixtures/seed_companies.json")
        records = json.loads(fixture.read_text(encoding="utf-8"))
        return [self._company_from_record(record) for record in records]

    @staticmethod
    def _company_from_record(record: dict) -> RawCompany:
        founders = [
            RawFounder(
                name=founder["name"],
                title=founder["title"],
                linkedin_url=founder.get("linkedin_url"),
                background=founder["background"],
                evidence_url=founder.get("evidence_url"),
            )
            for founder in record.get("founders", [])
        ]
        signals = [
            RawSignal(
                signal_type=signal["signal_type"],
                title=signal["title"],
                summary=signal["summary"],
                signal_date=signal["signal_date"],
                strength=float(signal["strength"]),
                source=signal["source"],
                evidence_url=signal["evidence_url"],
            )
            for signal in record.get("signals", [])
        ]
        return RawCompany(
            name=record["name"],
            website_url=record["website_url"],
            category=record["category"],
            vertical=record["vertical"],
            buyer=record["buyer"],
            hq_country=record["hq_country"],
            hq_region=record["hq_region"],
            founded_year=record.get("founded_year"),
            employee_count=record.get("employee_count"),
            stage=record["stage"],
            description=record["description"],
            source=record.get("source", "public_seed"),
            mutual_connections=int(record.get("mutual_connections", 0)),
            founders=founders,
            signals=signals,
        )
