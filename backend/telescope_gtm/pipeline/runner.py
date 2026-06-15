from __future__ import annotations

from dagster import materialize

from telescope_gtm.pipeline.assets import (
    activation_queue,
    canonical_deal_graph,
    company_feature_snapshots,
    source_company_records,
)
from telescope_gtm.repository import latest_run


ASSETS = [
    source_company_records,
    canonical_deal_graph,
    company_feature_snapshots,
    activation_queue,
]


def run_materialization() -> dict:
    result = materialize(ASSETS, raise_on_error=True)
    run = latest_run() or {}
    return {
        "success": bool(result.success),
        "dagster_run_id": result.run_id,
        "latest_run": run,
    }
