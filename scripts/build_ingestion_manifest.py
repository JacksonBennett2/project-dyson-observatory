#!/usr/bin/env python3
"""Build a reproducibility manifest for a bounded Gaia preview and its integrity audit."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def build_manifest(preview: dict, audit: dict, payload_bytes: bytes, code_commit: str | None = None) -> dict:
    query = preview.get("query") or {}
    retrieval_time = preview.get("retrieved_at_utc")
    if not isinstance(retrieval_time, str) or not retrieval_time.strip():
        raise ValueError("preview must include retrieved_at_utc")
    query_text = query.get("adql")
    if not isinstance(query_text, str) or not query_text.strip():
        raise ValueError("preview must include exact ADQL query text")
    if preview.get("catalogue") != "Gaia DR3":
        raise ValueError("only Gaia DR3 previews are supported")
    if preview.get("dataset_state") != "unreviewed_preview_not_for_publication":
        raise ValueError("preview must remain explicitly unreviewed")
    if audit.get("audit_type") != "engineering_integrity_only_not_scientific_validation":
        raise ValueError("audit must be the engineering-only integrity audit")
    if audit.get("status") not in {"pass", "fail"}:
        raise ValueError("audit status must be pass or fail")

    query_hash = sha256_bytes(query_text.encode("utf-8"))
    retrieved = datetime.fromisoformat(retrieval_time.replace("Z", "+00:00"))
    batch_stamp = retrieved.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    records = preview.get("records") or []
    null_rates = audit.get("null_rates") or {}
    null_summary = {
        field: float(details["null_fraction"])
        for field, details in null_rates.items()
        if isinstance(details, dict) and isinstance(details.get("null_fraction"), (int, float))
    }

    return {
        "manifest_version": 1,
        "batch_id": f"PDI-GAIA-DR3-{query_hash[:12].upper()}-{batch_stamp}",
        "source": {
            "archive": preview.get("archive", "ESA Gaia Archive"),
            "catalogue": "Gaia DR3",
            "release": "DR3",
            "endpoint": preview.get("tap_endpoint", "https://gea.esac.esa.int/tap-server/tap/sync"),
            "data_license": None,
            "documentation_uri": "https://gea.esac.esa.int/archive/documentation/"
        },
        "query": {
            "interface": "TAP/ADQL",
            "coordinate_system": query.get("coordinate_system"),
            "parameters": {
                "ra_deg": query.get("center_ra_deg"),
                "dec_deg": query.get("center_dec_deg"),
                "radius_deg": query.get("cone_radius_deg"),
                "row_limit": query.get("row_limit")
            },
            "query_text": query_text,
            "query_sha256": query_hash
        },
        "retrieval": {
            "started_at_utc": preview.get("retrieval_started_at_utc", retrieval_time),
            "completed_at_utc": retrieval_time,
            "adapter_version": "0.1.0",
            "code_commit": code_commit,
            "cache_policy": "no_cache",
            "cache_key": None,
            "response_sha256": None
        },
        "processing": {
            "normalization_version": "gaia-dr3-preview-v1",
            "transformations": ["Gaia TAP JSON row normalization", "engineering integrity audit"],
            "distance_inference_performed": False,
            "scientific_selection_cuts_applied": False
        },
        "result": {
            "row_count": len(records),
            "unique_object_count": audit.get("unique_source_ids", 0),
            "payload_sha256": sha256_bytes(payload_bytes),
            "integrity_state": "passed" if audit["status"] == "pass" else "failed",
            "artifact_uri": None,
            "null_summary": null_summary
        },
        "review": {
            "scientific_review_state": "unreviewed",
            "reviewed_by": None,
            "reviewed_at_utc": None,
            "publication_approved": False,
            "review_note": "Engineering integrity audit only; no scientific review or publication approval."
        }
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("--output", type=Path, default=Path("gaia-ingestion-manifest.json"))
    args = parser.parse_args()
    try:
        payload_bytes = args.preview.read_bytes()
        preview = json.loads(payload_bytes.decode("utf-8"))
        audit = json.loads(args.audit.read_text(encoding="utf-8"))
        manifest = build_manifest(preview, audit, payload_bytes, os.environ.get("GITHUB_SHA"))
        args.output.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"ERROR: cannot build ingestion manifest: {exc}", file=sys.stderr)
        return 2
    print(f"Wrote provenance manifest {manifest['batch_id']} ({manifest['result']['row_count']} rows).")
    print("Manifest remains scientifically unreviewed and publication_approved=false.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
