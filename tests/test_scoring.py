import unittest

from acr_pipeline.generate_data import generate_synthetic_customers
from acr_pipeline.scoring import calculate_campaign_score, select_priority_customers


class ScoringTests(unittest.TestCase):
    def test_score_rewards_target_profile(self):
        data = generate_synthetic_customers(2, seed=2)
        data.loc[
            0,
            ["age", "in_arrears", "education", "employment", "annual_average_balance"],
        ] = [38, 0, "Universitario", "Gerente", 3_000_000]
        data.loc[
            1,
            ["age", "in_arrears", "education", "employment", "annual_average_balance"],
        ] = [70, 1, "Enseñanza Básica", "Jubilado", -100_000]
        scores = calculate_campaign_score(data)
        self.assertGreater(scores.iloc[0], scores.iloc[1])

    def test_priority_selection_is_ranked_and_limited(self):
        selected = select_priority_customers(
            generate_synthetic_customers(300, seed=12),
            top_n=25,
        )
        self.assertEqual(len(selected), 25)
        self.assertEqual(selected["priority_rank"].tolist(), list(range(1, 26)))
        self.assertTrue(selected["campaign_score"].is_monotonic_decreasing)


if __name__ == "__main__":
    unittest.main()
