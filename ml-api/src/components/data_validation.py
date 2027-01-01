import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd
from src.exception import CKDException
from src.logger import get_logger

logger = get_logger(__name__)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent

NUMERICAL_COLS = [
    "age", "bp", "sg", "al", "su", "bgr", "bu",
    "sc", "sod", "pot", "hemo", "pcv", "wc", "rc",
]
CATEGORICAL_COLS = ["rbc", "pc", "pcc", "ba"]
TARGET_COL = "classification"


@dataclass
class DataValidationConfig:
    report_path: Path = ROOT_DIR / "artifacts" / "validation_report.json"
    required_columns: list[str] = field(
        default_factory=lambda: NUMERICAL_COLS + CATEGORICAL_COLS + [TARGET_COL]
    )


class DataValidation:
    def __init__(self, config: DataValidationConfig | None = None):
        self.config = config or DataValidationConfig()

    def validate_dataset(self, train_path: Path, test_path: Path) -> bool:
        logger.info("Starting Data Validation")
        try:
            train_df = pd.read_csv(train_path)
            test_df = pd.read_csv(test_path)

            missing_train = [c for c in self.config.required_columns if c not in train_df.columns]
            missing_test = [c for c in self.config.required_columns if c not in test_df.columns]

            valid_targets = {"ckd", "notckd"}
            unexpected_targets = set(train_df[TARGET_COL].dropna().unique()) - valid_targets

            is_valid = not missing_train and not missing_test and not unexpected_targets

            report = {
                "is_valid": is_valid,
                "train_rows": len(train_df),
                "test_rows": len(test_df),
                "missing_train_columns": missing_train,
                "missing_test_columns": missing_test,
                "unexpected_targets": list(unexpected_targets),
                "missing_values_in_train": train_df.isnull().sum().to_dict(),
            }

            with open(self.config.report_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)

            if not is_valid:
                raise ValueError(f"Data validation failed: {report}")

            logger.info("Data Validation passed successfully")
            return True
        except Exception as e:
            raise CKDException(e, sys)
