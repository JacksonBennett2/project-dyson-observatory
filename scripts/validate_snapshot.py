#!/usr/bin/env python3
"""Validate the public dashboard snapshot without third-party dependencies."""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/dashboard.json")
data = json.loads(path.read_text(encoding="utf-8"))
errors = []

def require(condition, message):
    if not condition:
        errors.append(message)

require(data.get("project") == "Project Dyson", "project must be 'Project Dyson'")
require(data.get("version") == 1, "unsupported dashboard schema version")
try:
    datetime.fromisoformat(str(data.get("generated_utc", "")).replace("Z", "+00:00"))
except ValueError:
    errors.append("generated_utc must be an ISO-8601 timestamp")

state = data.get("state", {})
require(isinstance(state, dict), "state must be an object")
require(state.get("run_status") in {"completed", "in_progress", "queued", "failed", "unknown"}, "state.run_status is invalid")
for field in ("phase", "current_experiment", "last_completed", "last_completed_summary"):
    require(isinstance(state.get(field), str) and bool(state[field].strip()), f"state.{field} must be a non-empty string")

metrics = data.get("metrics", {})
sources = data.get("sources", [])
require(isinstance(metrics, dict), "metrics must be an object")
require(isinstance(sources, list), "sources must be an array")
if isinstance(sources, list):
    require(metrics.get("sources") == len(sources), "metrics.sources must equal the number of source records")
    seen = set()
    allowed_roles = {"reddest_strict_quality", "typical_color_control"}
    for index, source in enumerate(sources):
        prefix = f"sources[{index}]"
        require(isinstance(source, dict), f"{prefix} must be an object")
        if not isinstance(source, dict):
            continue
        sid = source.get("id")
        require(isinstance(sid, str) and bool(sid.strip()), f"{prefix}.id must be non-empty")
        if sid in seen:
            errors.append(f"duplicate source id: {sid}")
        seen.add(sid)
        require(source.get("role") in allowed_roles, f"{prefix}.role is not recognized")
        for key, low, high, high_exclusive in (("ra", 0, 360, True), ("dec", -90, 90, False)):
            value = source.get(key)
            ok = isinstance(value, (int, float)) and math.isfinite(value) and value >= low and (value < high if high_exclusive else value <= high)
            require(ok, f"{prefix}.{key} must be finite and within [{low}, {high}{')' if high_exclusive else ']'}")
        require(isinstance(source.get("w2w3"), (int, float)) and math.isfinite(source["w2w3"]), f"{prefix}.w2w3 must be finite")
        require("pixel" in source, f"{prefix}.pixel is required")
        photometry = source.get("photometry")
        if photometry is not None:
            require(isinstance(photometry, dict), f"{prefix}.photometry must be an object")
            if isinstance(photometry, dict):
                for field in ("catalogue", "release", "magnitude_system", "source_experiment", "source_record_url"):
                    require(isinstance(photometry.get(field), str) and bool(photometry[field].strip()), f"{prefix}.photometry.{field} must be non-empty")
                bands = photometry.get("bands", {})
                require(isinstance(bands, dict), f"{prefix}.photometry.bands must be an object")
                if isinstance(bands, dict):
                    for band in ("W1", "W2", "W3", "W4"):
                        measurement = bands.get(band)
                        require(isinstance(measurement, dict), f"{prefix}.photometry.bands.{band} is required")
                        if not isinstance(measurement, dict):
                            continue
                        for field in ("wavelength_um", "magnitude", "uncertainty", "flux_jy", "flux_error_jy", "snr"):
                            val = measurement.get(field)
                            require(isinstance(val, (int, float)) and math.isfinite(val), f"{prefix}.photometry.bands.{band}.{field} must be finite")
                        for field in ("uncertainty", "flux_jy", "flux_error_jy", "snr"):
                            val = measurement.get(field)
                            if isinstance(val, (int, float)):
                                require(val >= 0, f"{prefix}.photometry.bands.{band}.{field} cannot be negative")
                        require(isinstance(measurement.get("quality_usable"), bool), f"{prefix}.photometry.bands.{band}.quality_usable must be boolean")
                        require(bool(measurement.get("origin")), f"{prefix}.photometry.bands.{band}.origin is required")


for key, value in metrics.items():
    if isinstance(value, (int, float)):
        require(value >= 0, f"metrics.{key} cannot be negative")

if errors:
    print("PUBLIC SNAPSHOT VALIDATION FAILED")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print(f"PUBLIC SNAPSHOT VALID: {len(sources)} unique sources; schema v{data['version']}; generated {data['generated_utc']}")
