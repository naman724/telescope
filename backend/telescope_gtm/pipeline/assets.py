from __future__ import annotations

from datetime import date, datetime, timezone

from dagster import MetadataValue, asset

from telescope_gtm.repository import (
    create_activation_item,
    finish_run,
    get_company_rows,
    get_evidence_count,
    get_signals,
    has_partner_decision,
    latest_feature_rows,
    start_run,
    upsert_features,
    upsert_raw_companies,
)
from telescope_gtm.services.features import compute_company_features
from telescope_gtm.services.identity import dedupe_companies
from telescope_gtm.services.scoring import is_priority_candidate
from telescope_gtm.sources.harmonic import HarmonicSource
from telescope_gtm.sources.public import PublicSource
from telescope_gtm.utils import stable_id


@asset(group_name="foundation")
def source_company_records(context):
    harmonic_records = HarmonicSource().fetch_companies()
    if harmonic_records:
        context.add_output_metadata({"source": MetadataValue.text("harmonic")})
        return dedupe_companies(harmonic_records)

    records = PublicSource().fetch_companies()
    context.add_output_metadata(
        {
            "source": MetadataValue.text("public_seed"),
            "records": MetadataValue.int(len(records)),
        }
    )
    return dedupe_companies(records)


@asset(group_name="foundation")
def canonical_deal_graph(context, source_company_records):
    source = source_company_records[0].source if source_company_records else "empty"
    run_id = stable_id(
        "run",
        datetime.now(timezone.utc).isoformat(timespec="microseconds"),
        source,
        len(source_company_records),
    )
    start_run(run_id, source, len(source_company_records))
    loaded = upsert_raw_companies(source_company_records)
    finish_run(run_id, "loaded", loaded, "Canonical deal graph refreshed")
    context.add_output_metadata(
        {
            "companies_loaded": MetadataValue.int(loaded["companies_loaded"]),
            "signals_loaded": MetadataValue.int(loaded["signals_loaded"]),
            "run_id": MetadataValue.text(run_id),
        }
    )
    return {**loaded, "run_id": run_id}


@asset(group_name="modeling")
def company_feature_snapshots(context, canonical_deal_graph):
    feature_date = date.today().isoformat()
    rows = get_company_rows()
    snapshots = []
    for company in rows:
        signals = get_signals(company["id"])
        features = compute_company_features(company, signals, get_evidence_count(company["id"]))
        upsert_features(company["id"], feature_date, features)
        snapshots.append(
            {
                "company_id": company["id"],
                "priority_score": features.priority_score,
                "sub_niche": features.sub_niche,
            }
        )

    context.add_output_metadata(
        {
            "snapshots": MetadataValue.int(len(snapshots)),
            "feature_date": MetadataValue.text(feature_date),
        }
    )
    return snapshots


@asset(group_name="activation")
def activation_queue(context, company_feature_snapshots):
    queued = 0
    for company in latest_feature_rows():
        feature_payload = company["features"]
        feature_proxy = type("FeatureProxy", (), feature_payload)
        if is_priority_candidate(feature_proxy) and not has_partner_decision(company["id"]):
            create_activation_item(company, feature_payload)
            queued += 1

    context.add_output_metadata({"queued": MetadataValue.int(queued)})
    return {"queued": queued}
