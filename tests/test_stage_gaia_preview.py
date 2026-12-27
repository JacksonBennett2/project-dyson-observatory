import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from stage_gaia_preview import stage

class StageGaiaPreviewTests(unittest.TestCase):
    def fixtures(self, root):
        preview = {"catalogue":"Gaia DR3","dataset_state":"unreviewed_preview_not_for_publication","records":[{"source_id":"1","distance_pc":None}]}
        raw = json.dumps(preview, separators=(",", ":")).encode()
        preview_path = root / "preview.json"
        preview_path.write_bytes(raw)
        manifest = {
            "manifest_version":1,
            "batch_id":"PDI-GAIA-DR3-ABCDEF-20261227T000000Z",
            "source":{"catalogue":"Gaia DR3"},
            "query":{"query_text":"SELECT source_id FROM gaiadr3.gaia_source","query_sha256":hashlib.sha256(b"SELECT source_id FROM gaiadr3.gaia_source").hexdigest()},
            "processing":{"distance_inference_performed":False,"scientific_selection_cuts_applied":False},
            "result":{"integrity_state":"passed","payload_sha256":hashlib.sha256(raw).hexdigest(),"row_count":1},
            "review":{"scientific_review_state":"unreviewed","publication_approved":False}
        }
        manifest_path = root / "manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        return preview_path, manifest_path

    def test_stages_to_quarantine_and_never_public(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); preview,manifest=self.fixtures(root)
            target=stage(preview,manifest,root/"out")
            status=json.loads((target/"STAGING.json").read_text())
            self.assertEqual(status["staging_state"],"quarantined_unreviewed")
            self.assertFalse(status["public_map_eligible"])
            self.assertFalse(status["publication_approved"])
            self.assertTrue((target/"preview.json").exists())
            self.assertTrue((target/"manifest.json").exists())

    def test_rejects_unsafe_manifest_states(self):
        for key,value in [("publication_approved",True),("integrity_state","failed"),("distance_inference_performed",True)]:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as temp:
                root=Path(temp); preview,manifest_path=self.fixtures(root)
                manifest=json.loads(manifest_path.read_text())
                if key=="publication_approved": manifest["review"][key]=value
                elif key=="integrity_state": manifest["result"][key]=value
                else: manifest["processing"][key]=value
                manifest_path.write_text(json.dumps(manifest))
                with self.assertRaises(ValueError): stage(preview,manifest_path,root/"out")

    def test_rejects_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); preview,manifest=self.fixtures(root)
            payload=json.loads(preview.read_text())\n            payload["records"][0]["source_id"]="tampered"\n            preview.write_text(json.dumps(payload,separators=(",",":")))
            with self.assertRaisesRegex(ValueError,"checksum"): stage(preview,manifest,root/"out")

if __name__ == "__main__":
    unittest.main()
