from __future__ import annotations

import hashlib
import re
from urllib.parse import urlparse


DOMAIN_PREFIXES = ("www.", "app.", "go.")


def normalize_domain(value: str) -> str:
    raw = value.strip().lower()
    if not raw:
        return ""

    if "://" not in raw:
        raw = f"https://{raw}"

    parsed = urlparse(raw)
    host = parsed.netloc or parsed.path
    host = host.split("@")[-1].split(":")[0].strip(".")

    for prefix in DOMAIN_PREFIXES:
        if host.startswith(prefix):
            host = host.removeprefix(prefix)
            break

    return host


def stable_id(*parts: object) -> str:
    payload = "|".join(str(part).strip().lower() for part in parts if part is not None)
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()[:16]


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def clamp(value: float, lower: float = 0.0, upper: float = 100.0) -> float:
    return max(lower, min(upper, value))
