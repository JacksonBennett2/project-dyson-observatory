#!/usr/bin/env python3
"""Engineering integrity audit for an unreviewed Gaia DR3 preview; no science cuts."""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

REQUIRED = (
    "catalogue", "source_id", "reference_frame", "coordinate_epoch",
    "ra_deg", "dec_deg", "parallax_mas", "parallax_uncertainty_mas",
    "distance_pc", "distance_method", "review_state",
)
NUMERIC_FIELDS = (
    "ra_deg", "dec_deg", "parallax_mas", "parallax_uncertainty_mas",
    "parallax_snr", "proper_motion_ra_mas_yr", "proper_motion_dec_mas_yr",
    "radial_velocity_km_s", "g_mean_magnitude", "ruwe",
)
SUMMARY_FIELDS = (
    "parallax_mas", "parallax_uncertainty_mas", "proper_motion_ra_mas_yr",
    "proper_motion_dec_mas_yr", "radial_velocity_km_s", "g_mean_magnitude", "ruwe",
)


def finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def audit_payload(payload):
    """Return an audit report; only structural/provenance failures fail the audit.

    Null-rate summaries and unusual but valid measurements are descriptive. This
    deliberately applies no RUWE, parallax-SNR, or candidate-selection thresholds.
    """
    errors = []
    warnings = []
    if not isinstance(payload, dict):
        return {"status": "fail", "errors": ["top-level JSON value must be an object"], "warnings": []}

    if payload.get("dataset_state") != "unreviewed_preview_not_for_publication":
        errors.append("dataset_state must remain unreviewed_preview_not_for_publication")
    if payload.get("catalogue") != "Gaia DR3":
        errors.append("catalogue must be Gaia DR3")
    if not isinstance(payload.get("retrieved_at_utc"), str) or not payload["retrieved_at_utc"].strip():
        errors.append("retrieved_at_utc must be a non-empty timestamp string")
    query = payload.get("query")
    if not isinstance(query, dict) or query.get("coordinate_system") != "ICRS":
        errors.append("query must record coordinate_system=ICRS")
    records = payload.get("records")
    if not isinstance(records, list):
        errors.append("records must be an array")
        records = []
    if payload.get("returned_rows") != len(records):
        errors.append("returned_rows must equal the records array length")

    seen = set()
    null_counts = Counter()
    for index, row in enumerate(records):
        prefix = f"records[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{prefix} must be an object")
            continue
        missing = [field for field in REQUIRED if field not in row]
        if missing:
            errors.append(f"{prefix} missing required fields: {', '.join(missing)}")
            continue
        source_id = row.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"{prefix}.source_id must be a non-empty string")
        elif source_id in seen:
            errors.append(f"duplicate Gaia source_id: {source_id}")
        else:
            seen.add(source_id)

        if row.get("catalogue") != "Gaia DR3":
            errors.append(f"{prefix}.catalogue must be Gaia DR3")
        if row.get("reference_frame") != "ICRS":
            errors.append(f"{prefix}.reference_frame must be ICRS")
        if row.get("coordinate_epoch") != "J2016.0":
            errors.append(f"{prefix}.coordinate_epoch must be J2016.0")
        if row.get("review_state") != "unreviewed_preview":
            errors.append(f"{prefix}.review_state must remain unreviewed_preview")
        if row.get("distance_pc") is not None or row.get("distance_method") is not None:
            errors.append(f"{prefix} must not contain inferred distance values")

        ra, dec = row.get("ra_deg"), row.get("dec_deg")
        if not finite_number(ra) or not 0 <= ra < 360:
            errors.append(f"{prefix}.ra_deg must be finite and in [0, 360)")
        if not finite_number(dec) or not -90 <= dec <= 90:
            errors.append(f"{prefix}.dec_deg must be finite and in [-90, 90]")

        for field in NUMERIC_FIELDS:
            value = row.get(field)
            if value is not None and not finite_number(value):
                errors.append(f"{prefix}.{field} must be a finite number or null")
        uncertainty = row.get("parallax_uncertainty_mas")
        if finite_number(uncertainty) and uncertainty < 0:
            errors.append(f"{prefix}.parallax_uncertainty_mas cannot be negative")
        ruwe = row.get("ruwe")
        if finite_number(ruwe) and ruwe <= 0:
            warnings.append(f"{prefix}.ruwe is non-positive; retained without a scientific quality cut")

        for field in SUMMARY_FIELDS:
            if row.get(field) is None:
                null_counts[field] += 1

    total = len(records)
    null_rates = {
        field: {
            "null_count": null_counts[field],
            "total_count": total,
            "null_fraction": (null_counts[field] / total) if total else None,
        }
        for field in SUMMARY_FIELDS
    }
    if not records:
        warnings.append("preview returned zero rows; this is not itself a structural failure")
    report = {
        "status": "fail" if errors else "pass",
        "audit_type": "engineering_integrity_only_not_scientific_validation",
        "catalogue": payload.get("catalogue"),
        "dataset_state": payload.get("dataset_state"),
        "returned_rows": len(records),
        "unique_source_ids": len(seen),
        "null_rates": null_rates,
        "errors": errors,
        "warnings": warnings,
        "scientific_selection_cuts_applied": False,
        "distance_inference_performed": False,
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Gaia preview JSON file")
    parser.add_argument("--report", type=Path, help="Optional JSON audit report output")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read preview JSON: {exc}", file=sys.stderr)
        return 2
    report = audit_payload(payload)
    rendered = json.dumps(report, indent=2, allow_nan=False)
    print(rendered)
    if args.report:
        try:
            args.report.write_text(rendered + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"ERROR: cannot write audit report: {exc}", file=sys.stderr)
            return 2
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
