#!/usr/bin/env python3
"""Fetch a bounded Gaia DR3 TAP preview; never publishes or infers stellar distances."""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TAP_SYNC = "https://gea.esac.esa.int/tap-server/tap/sync"
RELEASE = "Gaia DR3"
MAX_RADIUS_DEG = 5.0
MAX_ROWS = 1000
TIMEOUT_SECONDS = 30
RETRIES = 2

COLUMNS = (
    "source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
    "radial_velocity, phot_g_mean_mag, ruwe, astrometric_params_solved, "
    "visibility_periods_used"
)


def build_adql(ra: float, dec: float, radius: float, limit: int) -> str:
    """Build a bounded cone search; input validation occurs before interpolation."""
    validate_parameters(ra, dec, radius, limit)
    return (
        f"SELECT TOP {limit} {COLUMNS} FROM gaiadr3.gaia_source "
        "WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), "
        f"CIRCLE('ICRS', {ra:.8f}, {dec:.8f}, {radius:.8f})) "
        "ORDER BY source_id"
    )


def validate_parameters(ra: float, dec: float, radius: float, limit: int) -> None:
    values = (ra, dec, radius)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Coordinates and radius must be finite numbers.")
    if not 0 <= ra < 360:
        raise ValueError("RA must be in [0, 360) degrees.")
    if not -90 <= dec <= 90:
        raise ValueError("Dec must be in [-90, 90] degrees.")
    if not 0 < radius <= MAX_RADIUS_DEG:
        raise ValueError(f"Radius must be greater than 0 and at most {MAX_RADIUS_DEG} degrees.")
    if not 1 <= limit <= MAX_ROWS:
        raise ValueError(f"Row limit must be between 1 and {MAX_ROWS}.")


def normalize_record(row: dict) -> dict:
    """Preserve catalogue measurements; do not convert parallax into distance."""
    parallax = row.get("parallax")
    error = row.get("parallax_error")
    snr = None
    if isinstance(parallax, (int, float)) and isinstance(error, (int, float)) and error > 0:
        snr = parallax / error
    return {
        "catalogue": RELEASE,
        "source_id": str(row["source_id"]),
        "reference_frame": "ICRS",
        "coordinate_epoch": "J2016.0",
        "ra_deg": row.get("ra"),
        "dec_deg": row.get("dec"),
        "parallax_mas": parallax,
        "parallax_uncertainty_mas": error,
        "parallax_snr": snr,
        "proper_motion_ra_mas_yr": row.get("pmra"),
        "proper_motion_dec_mas_yr": row.get("pmdec"),
        "radial_velocity_km_s": row.get("radial_velocity"),
        "g_mean_magnitude": row.get("phot_g_mean_mag"),
        "ruwe": row.get("ruwe"),
        "astrometric_params_solved": row.get("astrometric_params_solved"),
        "visibility_periods_used": row.get("visibility_periods_used"),
        "distance_pc": None,
        "distance_method": None,
        "review_state": "unreviewed_preview",
    }


def parse_tap_payload(payload) -> list[dict]:
    """Accept row-oriented JSON or TAP JSON metadata/data table responses."""
    if isinstance(payload, list) and all(isinstance(row, dict) for row in payload):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("data"), list):
        rows = payload["data"]
        if all(isinstance(row, dict) for row in rows):
            return rows
        metadata = payload.get("metadata", [])
        names = [column.get("name") for column in metadata if isinstance(column, dict)]
        if names and all(isinstance(row, list) and len(row) == len(names) for row in rows):
            return [dict(zip(names, row)) for row in rows]
    raise ValueError("Gaia TAP response did not contain a supported JSON table.")


def fetch_json(adql: str) -> list[dict]:
    body = urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "json",
        "QUERY": adql,
    }).encode("utf-8")
    request = Request(
        TAP_SYNC,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded",
                 "User-Agent": "ProjectDysonObservatory/0.1 (bounded Gaia DR3 preview)"},
        method="POST",
    )
    last_error = None
    for attempt in range(RETRIES + 1):
        try:
            with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return parse_tap_payload(payload)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt < RETRIES:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Gaia TAP request failed after {RETRIES + 1} attempts: {last_error}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ra", type=float, required=True, help="ICRS right ascension in degrees")
    parser.add_argument("--dec", type=float, required=True, help="ICRS declination in degrees")
    parser.add_argument("--radius", type=float, default=0.25, help="Cone radius in degrees (max 5)")
    parser.add_argument("--limit", type=int, default=250, help="Maximum rows (max 1000)")
    parser.add_argument("--output", type=Path, default=Path("gaia-dr3-preview.json"))
    parser.add_argument("--fetch", action="store_true", help="Actually contact the public Gaia archive")
    args = parser.parse_args()

    try:
        adql = build_adql(args.ra, args.dec, args.radius, args.limit)
        if not args.fetch:
            print("DRY RUN — no network request made.")
            print(adql)
            return 0
        retrieval_started_at = datetime.now(timezone.utc).isoformat()
        rows = fetch_json(adql)
        retrieval_completed_at = datetime.now(timezone.utc).isoformat()
        records = [normalize_record(row) for row in rows]
        payload = {
            "dataset_state": "unreviewed_preview_not_for_publication",
            "catalogue": RELEASE,
            "archive": "ESA Gaia Archive",
            "tap_endpoint": TAP_SYNC,
            "retrieval_started_at_utc": retrieval_started_at,
            "retrieved_at_utc": retrieval_completed_at,
            "query": {
                "adql": adql,
                "coordinate_system": "ICRS",
                "center_ra_deg": args.ra,
                "center_dec_deg": args.dec,
                "cone_radius_deg": args.radius,
                "row_limit": args.limit,
            },
            "returned_rows": len(records),
            "distance_policy": (
                "No distances calculated. Parallax and uncertainty are preserved; "
                "distance inference requires a separately reviewed uncertainty-aware method."
            ),
            "records": records,
        }
        args.output.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(f"Wrote {len(records)} unreviewed Gaia DR3 preview rows to {args.output}")
        print("No public dashboard, object registry, or research-candidate state was changed.")
        return 0
    except (ValueError, RuntimeError, OSError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
