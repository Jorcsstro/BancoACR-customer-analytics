import unittest

from acr_pipeline.generate_data import generate_synthetic_customers
from acr_pipeline.quality import validate_customers


class QualityTests(unittest.TestCase):
    def test_synthetic_data_passes_quality_checks(self):
        report = validate_customers(generate_synthetic_customers(500, seed=7))
        self.assertTrue(report.passed)
        self.assertEqual(report.rows, 500)

    def test_duplicate_customer_id_fails(self):
        data = generate_synthetic_customers(20, seed=7)
        data.loc[1, "customer_id"] = data.loc[0, "customer_id"]
        with self.assertRaisesRegex(ValueError, "quality checks failed"):
            validate_customers(data)


if __name__ == "__main__":
    unittest.main()
