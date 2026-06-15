from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from telescope_gtm.config import get_settings
from telescope_gtm.models import RawCompany


class HarmonicSource:
    """Best-effort Harmonic adapter.

    Harmonic's public site points API users to console-hosted docs, so this
    adapter stays conservative: it is disabled without credentials and returns
    no records if the configured API shape does not match the account.
    """

    name = "harmonic"

    def fetch_companies(self) -> list[RawCompany]:
        settings = get_settings()
        if not settings.harmonic_api_key or not settings.harmonic_api_base_url:
            return []

        query = urlencode(
            {
                "query": "US construction technology startups pre-seed seed field operations BIM estimating procurement payments safety",
                "limit": "25",
            }
        )
        url = f"{settings.harmonic_api_base_url.rstrip('/')}/companies/search?{query}"
        request = Request(
            url,
            headers={
                "Authorization": f"Bearer {settings.harmonic_api_key}",
                "Accept": "application/json",
                "User-Agent": "telescope-gtm-engine/0.1",
            },
        )

        try:
            with urlopen(request, timeout=20) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError):
            return []

        records = payload.get("companies") or payload.get("data") or []
        return [record for record in records if isinstance(record, RawCompany)]
