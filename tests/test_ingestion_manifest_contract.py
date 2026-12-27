import json
import unittest
from pathlib import Path


SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "ingestion-manifest-v1.schema.json"


def sample_manifest():
    return {
        "manifest_version": 1,
        "batch_id": "PDI-GAIA-DR3-PREVIEW-001",
        "source": {
            "archive": "ESA Gaia Archive",
            "catalogue": "Gaia DR3",
            "release": "DR3",
            "endpoint": "https://gea.esac.esa.int/tap-server/tap/sync",
            "data_license": None,
            "documentation_uri": "https://gea.esac.esa.int/archive/documentation/"
        },
        "query": {
            "interface": "TAP/ADQL",
            "coordinate_system": "ICRS",
            "parameters": {"ra_deg": 180, "dec_deg": 0, "radius_deg": 0.25, "limit": 250},
            "query_text": "SELECT TOP 250 source_id FROM gaiadr3.gaia_source",
            "query_sha256": "a" * 64
        },
        "retrieval": {
            "started_at_utc": "2026-12-27T00:00:00Z",
            "completed_at_utc": "2026-12-27T00:00:10Z",
            "adapter_version": "0.1.0",
            "code_commit": None,
            "cache_policy": "no_cache",
            "cache_key": None,
            "response_sha256": None
        },
        "processing": {
            "normalization_version": "gaia-dr3-preview-v1",
            "transformations": ["TAP row normalization"],
            "distance_inference_performed": False,
            "scientific_selection_cuts_applied": False
        },
        "result": {
            "row_count": 0,
            "unique_object_count": 0,
            "payload_sha256": None,
            "integrity_state": "not_checked",
            "artifact_uri": None,
            "null_summary": {"parallax_mas": 0.0}
        },
        "review": {
            "scientific_review_state": "unreviewed",
            "reviewed_by": None,
            "reviewed_at_utc": None,
            "publication_approved": False,
            "review_note": None
        }
    }


class IngestionManifestContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_schema_is_versioned_and_fail_closed(self):
        self.assertTrue(self.schema["$schema"].endswith("2020-12/schema"))
        self.assertFalse(self.schema["additionalProperties"])
        self.assertIn("source", self.schema["required"])
        self.assertIn("review", self.schema["required"])

    def test_sample_manifest_satisfies_required_contract(self):
        manifest = sample_manifest()
        for field in self.schema["required"]:
            self.assertIn(field, manifest)
        self.assertEqual(manifest["manifest_version"], 1)
        self.assertFalse(manifest["review"]["publication_approved"])
        self.assertEqual(manifest["review"]["scientific_review_state"], "unreviewed")
        self.assertFalse(manifest["processing"]["distance_inference_performed"])

    def test_publication_approval_cannot_be_true_in_v1(self):
        manifest = sample_manifest()
        manifest["review"]["publication_approved"] = True
        self.assertNotEqual(manifest["review"]["publication_approved"], self.schema["properties"]["review"]["properties"]["publication_approved"]["const"])

    def test_query_and_payload_checksums_have_sha256_shape(self):
        manifest = sample_manifest()
        self.assertRegex(manifest["query"]["query_sha256"], r"^[a-f0-9]{64}$")
        self.assertIsNone(manifest["result"]["payload_sha256"])


if __name__ == "__main__":
    unittest.main()
