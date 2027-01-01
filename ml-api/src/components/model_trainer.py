import json
import sys
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from src.exception import CKDException
from src.logger import get_logger
from src.utils import save_object

logger = get_logger(__name__)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent


@dataclass
class ModelTrainerConfig:
    artifacts_dir: Path = ROOT_DIR / "artifacts"
    best_model_path: Path = ROOT_DIR / "artifacts" / "best_model.pkl"
    metrics_path: Path = ROOT_DIR / "artifacts" / "metrics.json"


class ModelTrainer:
    def __init__(self, config: ModelTrainerConfig | None = None):
        self.config = config or ModelTrainerConfig()

    def initiate_model_trainer(
        self,
        X_train: np.ndarray,
        X_test: np.ndarray,
        y_train: np.ndarray,
        y_test: np.ndarray,
    ) -> dict:
        logger.info("Starting Model Training")
        try:
            candidates = {
                "rf": RandomForestClassifier(n_estimators=200, random_state=42),
                "xgb": XGBClassifier(
                    n_estimators=150,
                    learning_rate=0.1,
                    max_depth=4,
                    eval_metric="logloss",
                    random_state=42,
                ),
                "lr": LogisticRegression(max_iter=1000, random_state=42),
                "svm": SVC(probability=True, random_state=42),
                "dt": DecisionTreeClassifier(max_depth=6, random_state=42),
            }

            metrics = {}
            best_key = None
            best_score = -1.0
            best_model = None

            for key, model in candidates.items():
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                y_prob = model.predict_proba(X_test)[:, 1]

                acc = float(accuracy_score(y_test, y_pred))
                f1 = float(f1_score(y_test, y_pred))
                auc = float(roc_auc_score(y_test, y_prob))

                metrics[key] = {
                    "accuracy": round(acc, 4),
                    "f1_score": round(f1, 4),
                    "roc_auc": round(auc, 4),
                }

                # Save every trained model as a pickle file
                save_object(self.config.artifacts_dir / f"{key}_model.pkl", model)
                logger.info(f"Trained [{key}] -> accuracy={acc:.4f}, f1={f1:.4f}, auc={auc:.4f}")

                if f1 > best_score:
                    best_score = f1
                    best_key = key
                    best_model = model

            save_object(self.config.best_model_path, best_model)

            summary = {
                "best_model": best_key,
                "best_f1_score": round(best_score, 4),
                "models": metrics,
            }
            with open(self.config.metrics_path, "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2)

            logger.info(f"Best model saved: [{best_key}] (F1={best_score:.4f})")
            return summary
        except Exception as e:
            raise CKDException(e, sys)
