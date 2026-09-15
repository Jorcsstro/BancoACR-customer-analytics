from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd


def _exact_age_distribution(rng: np.random.Generator, records: int) -> np.ndarray:
    shares = [0.029, 0.085, 0.506, 0.38]
    counts = [round(records * share) for share in shares]
    counts[-1] += records - sum(counts)
    ages = np.concatenate(
        [
            rng.integers(36, 45, counts[0]),
            rng.integers(45, 50, counts[1]),
            rng.integers(50, 60, counts[2]),
            np.clip(rng.normal(loc=65.5, scale=7.0, size=counts[3]), 60, 98).astype(int),
        ]
    )
    ages[-1] = 98
    rng.shuffle(ages)
    return ages


def generate_synthetic_customers(records: int = 45_200, seed: int = 42) -> pd.DataFrame:
    """Generate non-identifiable customers with the schema of the academic case."""
    rng = np.random.default_rng(seed)
    age = _exact_age_distribution(rng, records)
    marital_status = rng.choice(["Casado", "Soltero", "Divorciado"], records, p=[0.602, 0.283, 0.115])
    education = rng.choice(
        ["Enseñanza Básica", "Enseñanza Media", "Técnico Profesional", "Universitario"],
        records,
        p=[0.045, 0.17, 0.141, 0.644],
    )
    employment = rng.choice(
        [
            "Empresario",
            "Gerente",
            "Jubilado",
            "Obrero",
            "Trabajador Dependiente",
            "Trabajador Independiente",
            "Técnico",
        ],
        records,
        p=[0.035, 0.126, 0.075, 0.03, 0.609, 0.026, 0.099],
    )
    preferred_contact = rng.choice(["Celular", "Emailing", "Fono Particular"], records, p=[0.683, 0.205, 0.112])

    balance = rng.lognormal(mean=np.log(520_000), sigma=1.18, size=records)
    high_value = rng.random(records) < 0.035
    balance[high_value] *= rng.uniform(4, 12, high_value.sum())
    negative = rng.random(records) < 0.083
    balance[negative] = -rng.lognormal(mean=np.log(220_000), sigma=0.8, size=negative.sum())
    balance = np.rint(balance).astype(int)

    young_professional = (age < 45) & np.isin(education, ["Universitario", "Técnico Profesional"])
    mortgage_probability = np.clip(0.36 + 0.18 * (marital_status == "Casado") + 0.08 * (age >= 50), 0.05, 0.82)
    consumer_probability = np.clip(0.11 + 0.08 * (balance < 0) + 0.04 * young_professional, 0.03, 0.45)
    investments_probability = np.clip(
        0.03 + 0.08 * (balance > 1_500_000) + 0.05 * (education == "Universitario"), 0.01, 0.45
    )
    arrears_probability = np.clip(0.025 + 0.12 * (balance < 0) + 0.025 * (employment == "Obrero"), 0.005, 0.35)

    has_mortgage = (rng.random(records) < mortgage_probability).astype(int)
    has_consumer_loan = (rng.random(records) < consumer_probability).astype(int)
    has_investments = (rng.random(records) < investments_probability).astype(int)
    in_arrears = (rng.random(records) < arrears_probability).astype(int)
    advisor_contacts = rng.poisson(lam=2.2 + 1.4 * in_arrears + 0.4 * has_mortgage, size=records)

    today = date(2026, 5, 31)
    birth_dates = [today - timedelta(days=int(value * 365.2425 + rng.integers(0, 365))) for value in age]

    return pd.DataFrame(
        {
            "customer_id": np.arange(100_001, 100_001 + records),
            "birth_date": pd.to_datetime(birth_dates),
            "age": age,
            "employment": employment,
            "marital_status": marital_status,
            "education": education,
            "in_arrears": in_arrears,
            "annual_average_balance": balance,
            "has_mortgage": has_mortgage,
            "has_consumer_loan": has_consumer_loan,
            "preferred_contact": preferred_contact,
            "advisor_contacts": advisor_contacts,
            "has_investments": has_investments,
        }
    )
