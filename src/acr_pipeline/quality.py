from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


REQUIRED_COLUMNS = {
    "customer_id",
    "birth_date",
    "age",
    "employment",
    "marital_status",
    "education",
    "in_arrears",
    "annual_average_balance",
    "has_mortgage",
    "has_consumer_loan",
    "preferred_contact",
    "advisor_contacts",
    "has_investments",
}
BINARY_COLUMNS = ["in_arrears", "has_mortgage", "has_consumer_loan", "has_investments"]


@dataclass(frozen=True)
class QualityReport:
    rows: int
    duplicate_customer_ids: int
    missing_cells: int
    invalid_ages: int
    invalid_binary_values: int

    @property
    def passed(self) -> bool:
        return not any(
            [self.duplicate_customer_ids, self.missing_cells, self.invalid_ages, self.invalid_binary_values]
        )

    def as_dict(self) -> dict[str, int | bool]:
        return {**asdict(self), "passed": self.passed}


def validate_customers(data: pd.DataFrame, fail_on_error: bool = True) -> QualityReport:
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    invalid_binary = sum((~data[column].isin([0, 1])).sum() for column in BINARY_COLUMNS)
    report = QualityReport(
        rows=len(data),
        duplicate_customer_ids=int(data["customer_id"].duplicated().sum()),
        missing_cells=int(data[list(REQUIRED_COLUMNS)].isna().sum().sum()),
        invalid_ages=int((~data["age"].between(18, 110)).sum()),
        invalid_binary_values=int(invalid_binary),
    )
    if fail_on_error and not report.passed:
        raise ValueError(f"Data quality checks failed: {report.as_dict()}")
    return report
