import sys
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from src.components.data_validation import CATEGORICAL_COLS, NUMERICAL_COLS, TARGET_COL
from src.exception import CKDException
from src.logger import get_logger
from src.utils import save_object

logger = get_logger(__name__)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent


@dataclass
class DataTransformationConfig:
    preprocessor_path: Path = ROOT_DIR / "artifacts" / "preprocessor.pkl"
    feature_names_path: Path = ROOT_DIR / "artifacts" / "feature_names.csv"


class DataTransformation:
    def __init__(self, config: DataTransformationConfig | None = None):
        self.config = config or DataTransformationConfig()

    def build_preprocessor(self) -> ColumnTransformer:
        num_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        cat_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore")),
            ]
        )
        return ColumnTransformer(
            transformers=[
                ("num", num_pipeline, NUMERICAL_COLS),
                ("cat", cat_pipeline, CATEGORICAL_COLS),
            ]
        )

    def initiate_data_transformation(
        self, train_path: Path, test_path: Path
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Path]:
        logger.info("Starting Data Transformation")
        try:
            train_df = pd.read_csv(train_path)
            test_df = pd.read_csv(test_path)

            feature_cols = NUMERICAL_COLS + CATEGORICAL_COLS
            X_train = train_df[feature_cols]
            X_test = test_df[feature_cols]

            y_train = (train_df[TARGET_COL].str.strip() == "ckd").astype(int).to_numpy()
            y_test = (test_df[TARGET_COL].str.strip() == "ckd").astype(int).to_numpy()

            preprocessor = self.build_preprocessor()
            X_train_arr = preprocessor.fit_transform(X_train)
            X_test_arr = preprocessor.transform(X_test)

            # Extract clean feature names for SHAP explainability
            ohe = preprocessor.named_transformers_["cat"].named_steps["encoder"]
            cat_names = ohe.get_feature_names_out(CATEGORICAL_COLS).tolist()
            all_features = NUMERICAL_COLS + cat_names
            pd.DataFrame({"feature": all_features}).to_csv(
                self.config.feature_names_path, index=False
            )

            save_object(self.config.preprocessor_path, preprocessor)
            logger.info(
                f"Data Transformation complete. Features={len(all_features)}, "
                f"Saved preprocessor to {self.config.preprocessor_path}"
            )
            return X_train_arr, X_test_arr, y_train, y_test, self.config.preprocessor_path
        except Exception as e:
            raise CKDException(e, sys)
