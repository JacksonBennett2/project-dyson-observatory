import hashlib, json, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from stage_gaia_preview import stage

def fixtures(tmp_path):
    preview={"catalogue":"Gaia DR3","dataset_state":"unreviewed_preview_not_for_publication","records":[{"source_id":"1","distance_pc":None}]}
    raw=json.dumps(preview,separators=(",",":")).encode(); p=tmp_path/"preview.json"; p.write_bytes(raw)
    manifest={"manifest_version":1,"batch_id":"PDI-GAIA-DR3-ABCDEF-20261227T000000Z","source":{"catalogue":"Gaia DR3"},"processing":{"distance_inference_performed":False,"scientific_selection_cuts_applied":False},"result":{"integrity_state":"passed","payload_sha256":hashlib.sha256(raw).hexdigest(),"row_count":1},"review":{"scientific_review_state":"unreviewed","publication_approved":False}}
    m=tmp_path/"manifest.json"; m.write_text(json.dumps(manifest),encoding="utf-8"); return p,m

def test_stages_to_quarantine_and_never_public(tmp_path):
    p,m=fixtures(tmp_path); target=stage(p,m,tmp_path/"out"); status=json.loads((target/"STAGING.json").read_text())
    assert status["staging_state"]=="quarantined_unreviewed" and status["public_map_eligible"] is False and status["publication_approved"] is False
    assert (target/"preview.json").exists() and (target/"manifest.json").exists()

@pytest.mark.parametrize("mutate",[lambda m:m["review"].update(publication_approved=True),lambda m:m["result"].update(integrity_state="failed"),lambda m:m["processing"].update(distance_inference_performed=True)])
def test_rejects_unsafe_manifest_states(tmp_path,mutate):
    p,mp=fixtures(tmp_path); m=json.loads(mp.read_text()); mutate(m); mp.write_text(json.dumps(m))
    with pytest.raises(ValueError): stage(p,mp,tmp_path/"out")

def test_rejects_checksum_mismatch(tmp_path):
    p,m=fixtures(tmp_path); p.write_text('{"catalogue":"Gaia DR3"}')
    with pytest.raises(ValueError,match="checksum"): stage(p,m,tmp_path/"out")
