import unittest

from acr_pipeline.generate_data import generate_synthetic_customers
from acr_pipeline.transform import add_business_features, build_feature_matrix


class TransformTests(unittest.TestCase):
    def test_feature_matrix_has_expected_rows_and_no_missing_values(self):
        data = add_business_features(generate_synthetic_customers(200, seed=11))
        matrix, _ = build_feature_matrix(data)
        self.assertEqual(matrix.shape[0], 200)
        self.assertGreater(matrix.shape[1], 10)
        self.assertFalse((matrix != matrix).any())


if __name__ == "__main__":
    unittest.main()
