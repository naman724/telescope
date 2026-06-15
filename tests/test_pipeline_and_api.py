import os

from fastapi.testclient import TestClient


def test_pipeline_and_api_round_trip(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'telescope.db'}")

    from telescope_gtm.api import create_app
    from telescope_gtm.pipeline.runner import run_materialization

    result = run_materialization()
    assert result["success"] is True

    client = TestClient(create_app())
    companies = client.get("/api/companies").json()
    assert len(companies) >= 3
    assert companies[0]["priority_score"] >= companies[-1]["priority_score"]

    detail = client.get(f"/api/companies/{companies[0]['id']}").json()
    assert detail["founders"]
    assert detail["signals"]
    assert detail["evidence"]

    feedback = client.post(
        "/api/feedback",
        json={
            "company_id": companies[0]["id"],
            "action": "accepted",
            "note": "Relevant thesis fit.",
            "actor": "test",
        },
    )
    assert feedback.status_code == 200
    assert feedback.json()["action"] == "accepted"

    run_materialization()
    queued = client.get("/api/activation").json()
    assert all(item["company_id"] != companies[0]["id"] for item in queued)

    latest = client.get("/api/runs/latest").json()
    assert latest["status"] in {"loaded", "running"}
