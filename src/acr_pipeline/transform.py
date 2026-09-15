from __future__ import annotations

import re
import unicodedata

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder


COLUMN_ALIASES = {
    "idcliente": "customer_id",
    "fecha_nacimiento": "birth_date",
    "edad": "age",
    "actividad_laboral": "employment",
    "estado_civil": "marital_status",
    "nivel_educacional": "education",
    "tiene_mora": "in_arrears",
    "saldo_medio_anual": "annual_average_balance",
    "tiene_credito_hipotecario": "has_mortgage",
    "tiene_credito_de_consumo": "has_consumer_loan",
    "medio_de_contacto_preferente": "preferred_contact",
    "contactos_con_su_ejecutivo": "advisor_contacts",
    "tiene_inversiones": "has_investments",
}
BINARY_COLUMNS = ["in_arrears", "has_mortgage", "has_consumer_loan", "has_investments"]
NUMERIC_FEATURES = ["age", "annual_average_balance_model", "advisor_contacts"] + BINARY_COLUMNS
CATEGORICAL_FEATURES = ["employment", "marital_status", "education", "preferred_contact"]


def _slug(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"_+", "_", re.sub(r"[^a-zA-Z0-9]+", "_", normalized)).strip("_").lower()


def standardize_columns(data: pd.DataFrame) -> pd.DataFrame:
    renamed = {column: COLUMN_ALIASES.get(_slug(column), _slug(column)) for column in data.columns}
    result = data.rename(columns=renamed).copy()
    for column in BINARY_COLUMNS:
        if column in result:
            result[column] = (
                result[column]
                .astype(str)
                .map(_slug)
                .map({"si": 1, "1": 1, "true": 1, "no": 0, "0": 0, "false": 0})
            )
    if "birth_date" in result:
        result["birth_date"] = pd.to_datetime(result["birth_date"], errors="coerce")
    return result


def add_business_features(data: pd.DataFrame) -> pd.DataFrame:
    result = data.copy()
    lower, upper = result["annual_average_balance"].quantile([0.01, 0.99])
    result["annual_average_balance_model"] = result["annual_average_balance"].clip(lower, upper)
    result["product_count"] = result[["has_mortgage", "has_consumer_loan", "has_investments"]].sum(axis=1)
    result["age_band"] = pd.cut(
        result["age"],
        bins=[0, 44, 49, 59, np.inf],
        labels=["Under 45", "45 to 49", "50 to 59", "60 or older"],
    ).astype(str)
    return result


def build_feature_matrix(data: pd.DataFrame):
    numeric_pipeline = Pipeline(
        [("imputer", SimpleImputer(strategy="median")), ("scale", MinMaxScaler())]
    )
    categorical_pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("one_hot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    transformer = ColumnTransformer(
        [
            ("numeric", numeric_pipeline, NUMERIC_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )
    matrix = transformer.fit_transform(data)
    return matrix, transformer
