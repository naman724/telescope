from __future__ import annotations

from dagster import Definitions

from telescope_gtm.pipeline.assets import (
    activation_queue,
    canonical_deal_graph,
    company_feature_snapshots,
    source_company_records,
)

defs = Definitions(
    assets=[
        source_company_records,
        canonical_deal_graph,
        company_feature_snapshots,
        activation_queue,
    ]
)
