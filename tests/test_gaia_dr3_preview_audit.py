import unittest

from scripts.gaia_dr3_preview_audit import audit_payload


def sample_payload():
    return {
        "dataset_state": "unreviewed_preview_not_for_publication",
        "catalogue": "Gaia DR3",
        "retrieved_at_utc": "2026-12-27T00:00:00+00:00",
        "query": {"coordinate_system": "ICRS"},
        "returned_rows": 2,
        "records": [
            {
                "catalogue": "Gaia DR3", "source_id": "1001",
                "reference_frame": "ICRS", "coordinate_epoch": "J2016.0",
                "ra_deg": 12.5, "dec_deg": -4.0,
                "parallax_mas": -0.2, "parallax_uncertainty_mas": 0.1,
                "parallax_snr": -2.0, "proper_motion_ra_mas_yr": None,
                "proper_motion_dec_mas_yr": 2.0, "radial_velocity_km_s": None,
                "g_mean_magnitude": 14.2, "ruwe": 1.05,
                "distance_pc": None, "distance_method": None,
                "review_state": "unreviewed_preview",
            },
            {
                "catalogue": "Gaia DR3", "source_id": "1002",
                "reference_frame": "ICRS", "coordinate_epoch": "J2016.0",
                "ra_deg": 220.0, "dec_deg": 45.0,
                "parallax_mas": 1.2, "parallax_uncertainty_mas": 0.2,
                "parallax_snr": 6.0, "proper_motion_ra_mas_yr": 1.0,
                "proper_motion_dec_mas_yr": -1.0, "radial_velocity_km_s": 20.0,
                "g_mean_magnitude": 11.2, "ruwe": 0.99,
                "distance_pc": None, "distance_method": None,
                "review_state": "unreviewed_preview",
            },
        ],
    }


class GaiaPreviewAuditTests(unittest.TestCase):
    def test_valid_preview_passes_and_reports_null_rates(self):
        report = audit_payload(sample_payload())
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["unique_source_ids"], 2)
        self.assertEqual(report["null_rates"]["proper_motion_ra_mas_yr"]["null_count"], 1)
        self.assertFalse(report["scientific_selection_cuts_applied"])
        self.assertFalse(report["distance_inference_performed"])

    def test_duplicate_source_ids_fail(self):
        payload = sample_payload()
        payload["records"][1]["source_id"] = "1001"
        report = audit_payload(payload)
        self.assertEqual(report["status"], "fail")
        self.assertTrue(any("duplicate Gaia source_id" in item for item in report["errors"]))

    def test_out_of_range_coordinates_fail(self):
        payload = sample_payload()
        payload["records"][0]["ra_deg"] = 360.0
        report = audit_payload(payload)
        self.assertEqual(report["status"], "fail")
        self.assertTrue(any("ra_deg" in item for item in report["errors"]))

    def test_inferred_distance_or_changed_review_state_fails(self):
        payload = sample_payload()
        payload["records"][0]["distance_pc"] = 10.0
        payload["records"][1]["review_state"] = "reviewed"
        report = audit_payload(payload)
        self.assertEqual(report["status"], "fail")
        self.assertTrue(any("must not contain inferred distance" in item for item in report["errors"]))
        self.assertTrue(any("review_state" in item for item in report["errors"]))

    def test_negative_parallax_is_valid_measurement(self):
        report = audit_payload(sample_payload())
        self.assertEqual(report["status"], "pass")


if __name__ == "__main__":
    unittest.main()
