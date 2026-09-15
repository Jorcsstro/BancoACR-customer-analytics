from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_campaign_score(data: pd.DataFrame) -> pd.Series:
    age_score = np.select([data["age"] < 40, data["age"] < 45, data["age"] < 50], [40, 35, 20], default=0)
    no_arrears_score = np.where(data["in_arrears"].eq(0), 25, 0)
    education_score = data["education"].map(
        {"Universitario": 15, "Técnico Profesional": 12, "Enseñanza Media": 5}
    ).fillna(0)
    employment_score = data["employment"].map(
        {
            "Gerente": 10,
            "Empresario": 10,
            "Técnico": 8,
            "Trabajador Dependiente": 7,
            "Trabajador Independiente": 6,
        }
    ).fillna(0)
    balance_score = np.select(
        [
            data["annual_average_balance"] >= 2_000_000,
            data["annual_average_balance"] >= 1_000_000,
            data["annual_average_balance"] >= 0,
        ],
        [10, 7, 3],
        default=0,
    )
    return pd.Series(
        age_score + no_arrears_score + education_score + employment_score + balance_score,
        index=data.index,
        name="campaign_score",
    )


def select_priority_customers(data: pd.DataFrame, top_n: int = 200) -> pd.DataFrame:
    result = data.copy()
    result["campaign_score"] = calculate_campaign_score(result)
    result = result.sort_values(
        ["campaign_score", "annual_average_balance", "customer_id"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
    result["priority_rank"] = np.arange(1, len(result) + 1)
    return result.head(top_n).copy()
