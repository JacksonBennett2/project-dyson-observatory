import unittest

from scripts.gaia_dr3_preview import build_adql, normalize_record, parse_tap_payload, validate_parameters


class GaiaPreviewTests(unittest.TestCase):
    def test_query_is_bounded_and_uses_dr3(self):
        query = build_adql(180.0, -20.0, 0.25, 250)
        self.assertIn("FROM gaiadr3.gaia_source", query)
        self.assertIn("SELECT TOP 250", query)
        self.assertIn("CIRCLE('ICRS', 180.00000000, -20.00000000, 0.25000000)", query)

    def test_invalid_coordinates_and_limits_are_rejected(self):
        for args in ((360, 0, 1, 10), (0, 91, 1, 10), (0, 0, 5.1, 10), (0, 0, 1, 1001)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                validate_parameters(*args)

    def test_tap_metadata_and_data_rows_are_normalized(self):
        rows = parse_tap_payload({
            "metadata": [{"name": "source_id"}, {"name": "ra"}],
            "data": [[123, 45.0]],
        })
        self.assertEqual(rows, [{"source_id": 123, "ra": 45.0}])

    def test_normalizer_preserves_parallax_and_does_not_invent_distance(self):
        record = normalize_record({
            "source_id": 123456789,
            "ra": 12.5,
            "dec": -4.0,
            "parallax": 2.0,
            "parallax_error": 0.5,
            "pmra": 1.2,
            "pmdec": -2.3,
            "radial_velocity": None,
            "phot_g_mean_mag": 11.4,
            "ruwe": 1.05,
            "astrometric_params_solved": 31,
            "visibility_periods_used": 12,
        })
        self.assertEqual(record["source_id"], "123456789")
        self.assertEqual(record["parallax_snr"], 4.0)
        self.assertIsNone(record["distance_pc"])
        self.assertEqual(record["review_state"], "unreviewed_preview")

    def test_negative_parallax_is_preserved(self):
        record = normalize_record({"source_id": 7, "parallax": -0.2, "parallax_error": 0.1})
        self.assertEqual(record["parallax_mas"], -0.2)
        self.assertEqual(record["parallax_snr"], -2.0)
        self.assertIsNone(record["distance_pc"])


if __name__ == "__main__":
    unittest.main()
