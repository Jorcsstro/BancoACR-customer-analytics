# Executive summary

The pipeline processed 45,200 customer records and passed the configured data-quality checks.

K-Means was evaluated from k=2 to k=7. The selected four-cluster model obtained a sampled Silhouette score of 0.163. The result is used for commercial segmentation, not credit-risk decisions.

The scoring stage selected 200 reference customers. 100.0% are under 45 and 100.0% have no arrears in the synthetic dataset. Their average annual balance is CLP 3,543,474.
