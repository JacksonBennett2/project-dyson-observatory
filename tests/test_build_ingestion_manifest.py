import json
import unittest

from scripts.build_ingestion_manifest import build_manifest


def preview():
    return {
        "dataset_state": "unreviewed_preview_not_for_publication",
        "catalogue": "Gaia DR3",
        "archive": "ESA Gaia Archive",
        "tap_endpoint": "https://gea.esac.esa.int/tap-server/tap/sync",
        "retrieval_started_at_utc": "2026-12-27T00:00:00Z",
        "retrieved_at_utc": "2026-12-27T00:00:10Z",
        "query": {
            "coordinate_system": "ICRS",
            "center_ra_deg": 180,
            "center_dec_deg": 0,
            "cone_radius_deg": 0.25,
            "row_limit": 250,
            "adql": "SELECT TOP 250 source_id FROM gaiadr3.gaia_source"
        },
        "records": [{"source_id": "1"}, {"source_id": "2"}]
    }


def audit():
    return {
        "audit_type": "engineering_integrity_only_not_scientific_validation",
        "status": "pass",
        "unique_source_ids": 2,
        "null_rates": {
            "parallax_mas": {"null_count": 1, "total_count": 2, "null_fraction": 0.5}
        }
    }


class BuildIngestionManifestTests(unittest.TestCase):
    def test_manifest_records_provenance_and_integrity(self):
        payload = json.dumps(preview()).encode("utf-8")
        manifest = build_manifest(preview(), audit(), payload, "abc123")
        self.assertEqual(manifest["source"]["catalogue"], "Gaia DR3")
        self.assertEqual(manifest["query"]["coordinate_system"], "ICRS")
        self.assertEqual(manifest["retrieval"]["code_commit"], "abc123")
        self.assertEqual(manifest["retrieval"]["started_at_utc"], "2026-12-27T00:00:00Z")
        self.assertEqual(manifest["retrieval"]["completed_at_utc"], "2026-12-27T00:00:10Z")
        self.assertEqual(manifest["result"]["row_count"], 2)
        self.assertEqual(manifest["result"]["integrity_state"], "passed")
        self.assertEqual(manifest["result"]["null_summary"]["parallax_mas"], 0.5)
        self.assertFalse(manifest["review"]["publication_approved"])
        self.assertEqual(manifest["review"]["scientific_review_state"], "unreviewed")

    def test_failed_audit_is_recorded_as_failed_not_suppressed(self):
        result = audit()
        result["status"] = "fail"
        manifest = build_manifest(preview(), result, b"preview")
        self.assertEqual(manifest["result"]["integrity_state"], "failed")
        self.assertFalse(manifest["review"]["publication_approved"])

    def test_rejects_preview_with_reviewed_or_wrong_state(self):
        data = preview()
        data["dataset_state"] = "reviewed"
        with self.assertRaises(ValueError):
            build_manifest(data, audit(), b"preview")

    def test_rejects_non_engineering_audit(self):
        data = audit()
        data["audit_type"] = "scientific_validation"
        with self.assertRaises(ValueError):
            build_manifest(preview(), data, b"preview")


if __name__ == "__main__":
    unittest.main()
