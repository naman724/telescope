from __future__ import annotations

from typing import Protocol

from telescope_gtm.models import RawCompany


class SourceAdapter(Protocol):
    name: str

    def fetch_companies(self) -> list[RawCompany]:
        """Return raw company records from the source."""
