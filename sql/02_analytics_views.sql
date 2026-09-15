DROP VIEW IF EXISTS vw_segment_summary;
CREATE VIEW vw_segment_summary AS
SELECT
    segment_name,
    COUNT(*) AS customers,
    ROUND(AVG(age), 2) AS average_age,
    ROUND(AVG(annual_average_balance), 2) AS average_balance,
    ROUND(100.0 * AVG(in_arrears), 2) AS arrears_rate_pct,
    ROUND(100.0 * AVG(has_mortgage), 2) AS mortgage_rate_pct,
    ROUND(100.0 * AVG(has_consumer_loan), 2) AS consumer_loan_rate_pct,
    ROUND(100.0 * AVG(has_investments), 2) AS investments_rate_pct
FROM customer_segments
GROUP BY segment_name;

DROP VIEW IF EXISTS vw_priority_customer_summary;
CREATE VIEW vw_priority_customer_summary AS
SELECT
    COUNT(*) AS customers,
    ROUND(AVG(age), 2) AS average_age,
    ROUND(AVG(annual_average_balance), 2) AS average_balance,
    ROUND(100.0 * AVG(in_arrears), 2) AS arrears_rate_pct,
    ROUND(AVG(campaign_score), 2) AS average_score
FROM priority_customers;
