#!/usr/bin/env python3
"""Fail-closed publication-boundary checks for the public observatory repository."""
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PATHS = {
    ".github/workflows/pages.yml",
    ".github/workflows/validate.yml",
    ".github/workflows/gaia-preview.yml",
    "README.md",
    "compare/index.html",
    "companion/index.html",
    "explore/index.html",
    "data/dashboard.json",
    "docs/PUBLIC_DATA_MODEL.md",
    "docs/PUBLIC_RELEASE_POLICY.md",
    "docs/RELEASE_CHECKLIST.md",
    "docs/ROADMAP.md",
    "docs/STARSHIP_EXPLORER_ARCHITECTURE.md",
    "docs/GAIA_DR3_PREVIEW_ADAPTER.md",
    "docs/AI_SCIENCE_COMPANION_CHARTER.md",
    "docs/CATALOGUE_INGESTION_PIPELINE.md",
    "docs/IPHONE_GAIA_PREVIEW_GUIDE.md",
    "index.html",
    "observatory-cinematic.css",
    "methodology/index.html",
    "research/index.html",
    "schemas/dashboard-v1.schema.json",
    "schemas/object-registry-v1.schema.json",
    "schemas/ingestion-manifest-v1.schema.json",
    "scripts/check_accessibility.py",
    "scripts/check_public_boundary.py",
    "scripts/gaia_dr3_preview.py",
    "scripts/build_ingestion_manifest.py",
    "scripts/stage_gaia_preview.py",
    "scripts/gaia_dr3_preview_audit.py",
    "scripts/validate_snapshot.py",
    "source/index.html",
    "universe/index.html",
    "tests/test_gaia_dr3_preview.py",
    "tests/test_gaia_dr3_preview_audit.py",
    "tests/test_build_ingestion_manifest.py",
    "tests/test_ingestion_manifest_contract.py",
    "tests/test_stage_gaia_preview.py",
    "tests/observatory-browser.mjs",
}
ERRORS = []

def fail(message):
    ERRORS.append(message)

try:
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=ROOT, text=True
    ).split("\0")
except (OSError, subprocess.CalledProcessError) as exc:
    print(f"Cannot enumerate tracked public files: {exc}", file=sys.stderr)
    sys.exit(2)

tracked = {p for p in tracked if p}
for path in sorted(tracked - PUBLIC_PATHS):
    fail(f"unreviewed path is not on the public allowlist: {path}")
for path in sorted(PUBLIC_PATHS - tracked):
    fail(f"allowlisted public path is missing from git: {path}")

private_slug = "project" + "-" + "dyson"
private_url = re.compile(
    r"https?://github\.com/JacksonBennett2/" + re.escape(private_slug) + r"(?:/|$)",
    re.IGNORECASE,
)
credential_patterns = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"(?i)\b(?:password|passwd|client_secret|access_token|api_key)\s*[:=]\s*\S{8,}"),
]
internal_run_ids = {"516151" + "30730", "520891" + "53535"}

for rel in sorted(tracked & PUBLIC_PATHS):
    path = ROOT / rel
    if not path.is_file():
        fail(f"tracked public path is not a regular file: {rel}")
        continue
    if path.stat().st_size > 2_000_000:
        fail(f"public file exceeds 2 MB review limit: {rel}")
        continue
    try:
        content = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        fail(f"public file is not readable UTF-8 text: {rel}: {exc}")
        continue
    if private_url.search(content):
        fail(f"private repository URL found in public file: {rel}")
    for pattern in credential_patterns if rel != "scripts/check_public_boundary.py" else []:
        if pattern.search(content):
            fail(f"credential-like value found in public file: {rel} ({pattern.pattern})")
    for run_id in internal_run_ids:
        if run_id in content:
            fail(f"private execution identifier found in public file: {rel}")

dashboard_path = ROOT / "data/dashboard.json"
if dashboard_path.exists():
    try:
        data = json.loads(dashboard_path.read_text(encoding="utf-8"))
        state = data.get("state", {})
        for key in ("run_url", "last_completed_url"):
            value = state.get(key)
            if not isinstance(value, str):
                fail(f"dashboard.state.{key} must be a public URL")
            else:
                parsed = urlparse(value)
                if parsed.scheme != "https" or parsed.netloc != "github.com" or not parsed.path.startswith("/JacksonBennett2/project-dyson-observatory/"):
                    fail(f"dashboard.state.{key} must link to the public observatory repository")
        for index, source in enumerate(data.get("sources", [])):
            photometry = source.get("photometry") or {}
            if not photometry:
                continue
            url = photometry.get("source_record_url", "")
            host = urlparse(url).hostname or ""
            if host not in {"doi.org", "irsa.ipac.caltech.edu"}:
                fail(f"sources[{index}] photometry link is not an approved public catalogue host")
            if "private" in photometry.get("source_experiment", "").lower():
                fail(f"sources[{index}] photometry provenance describes private material")
    except (json.JSONDecodeError, AttributeError, TypeError) as exc:
        fail(f"cannot validate public dashboard boundary: {exc}")

if ERRORS:
    print("PUBLIC BOUNDARY CHECK FAILED")
    for error in ERRORS:
        print(f"- {error}")
    sys.exit(1)
print(f"PUBLIC BOUNDARY CHECK PASSED: {len(tracked)} tracked files; exact allowlist and public data links verified.")
