from telescope_gtm.models import RawCompany
from telescope_gtm.services.identity import dedupe_companies
from telescope_gtm.utils import normalize_domain


def test_normalize_domain_removes_protocol_path_and_www() -> None:
    assert normalize_domain("https://www.Example.com/path?q=1") == "example.com"


def test_dedupe_companies_uses_root_domain() -> None:
    first = RawCompany(
        name="BeamDraft",
        website_url="https://beamdraft.ai",
        category="Construction software",
        vertical="Construction technology",
        buyer="contractors",
        hq_country="USA",
        hq_region="Austin, TX",
        founded_year=2024,
        employee_count=10,
        stage="seed",
        description="AI estimating software",
        source="test",
    )
    second = RawCompany(
        name="Beam Draft",
        website_url="https://www.beamdraft.ai/about",
        category="Construction software",
        vertical="Construction technology",
        buyer="contractors",
        hq_country="USA",
        hq_region="Austin, TX",
        founded_year=2024,
        employee_count=10,
        stage="seed",
        description="AI estimating software",
        source="test",
    )
    assert len(dedupe_companies([first, second])) == 1
