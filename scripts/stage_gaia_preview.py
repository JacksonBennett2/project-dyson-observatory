#!/usr/bin/env python3
"""Place an integrity-passed Gaia preview into a local, non-public quarantine batch."""
from __future__ import annotations
import argparse, hashlib, json, shutil, sys
from pathlib import Path

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def stage(preview_path: Path, manifest_path: Path, output_dir: Path) -> Path:
    raw = preview_path.read_bytes()
    preview = json.loads(raw.decode("utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if preview.get("catalogue") != "Gaia DR3": raise ValueError("only Gaia DR3 previews may be staged")
    if preview.get("dataset_state") != "unreviewed_preview_not_for_publication": raise ValueError("preview is not in the required unreviewed state")
    if manifest.get("manifest_version") != 1: raise ValueError("unsupported manifest version")
    if manifest.get("source", {}).get("catalogue") != "Gaia DR3": raise ValueError("manifest catalogue does not match Gaia DR3")
    if manifest.get("review", {}).get("scientific_review_state") != "unreviewed": raise ValueError("manifest must remain scientifically unreviewed")
    if manifest.get("review", {}).get("publication_approved") is not False: raise ValueError("publication approval must be false")
    if manifest.get("processing", {}).get("distance_inference_performed") is not False: raise ValueError("distance inference must not be performed")
    if manifest.get("processing", {}).get("scientific_selection_cuts_applied") is not False: raise ValueError("scientific selection cuts are outside this preview")
    if manifest.get("result", {}).get("integrity_state") != "passed": raise ValueError("only integrity-passed previews can enter staging")
    if manifest.get("result", {}).get("payload_sha256") != sha256(raw): raise ValueError("preview checksum does not match manifest")
    records = preview.get("records", [])\n    if not isinstance(records, list): raise ValueError("preview records must be a list")\n    if manifest.get("result", {}).get("row_count") != len(records): raise ValueError("preview row count does not match manifest")\n    if any(record.get("distance_pc") is not None for record in records if isinstance(record, dict)): raise ValueError("preview contains a distance value despite the no-inference contract")\n    query_text = manifest.get("query", {}).get("query_text")\n    query_hash = manifest.get("query", {}).get("query_sha256")\n    if not isinstance(query_text, str) or hashlib.sha256(query_text.encode("utf-8")).hexdigest() != query_hash: raise ValueError("query checksum does not match manifest")
    batch_id = manifest.get("batch_id")
    if not isinstance(batch_id, str) or not batch_id.startswith("PDI-GAIA-DR3-"): raise ValueError("invalid Gaia batch identifier")
    target = output_dir / batch_id
    if target.exists(): raise FileExistsError(f"immutable batch already exists: {target}")
    target.mkdir(parents=True)
    shutil.copyfile(preview_path, target / "preview.json")
    shutil.copyfile(manifest_path, target / "manifest.json")
    status = {"batch_id":batch_id,"staging_state":"quarantined_unreviewed","public_map_eligible":False,"publication_approved":False,"scientific_review_state":"unreviewed","note":"Engineering integrity passed. Scientific review and explicit publication approval are still required."}
    (target / "STAGING.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    return target

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path); parser.add_argument("manifest", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("staging")); args = parser.parse_args()
    try: target = stage(args.preview, args.manifest, args.output_dir)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"ERROR: staging rejected: {exc}", file=sys.stderr); return 2
    print(f"Quarantined batch written to {target}; it is not public-map eligible."); return 0

if __name__ == "__main__": raise SystemExit(main())
