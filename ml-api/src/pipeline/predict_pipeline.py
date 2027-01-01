import sys
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import shap
from src.exception import CKDException
from src.logger import get_logger
from src.utils import load_object

logger = get_logger(__name__)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
MODELS_DIR = ROOT_DIR / "models"

MODEL_NAMES = {
    "rf": "Random Forest",
    "xgb": "XGBoost",
    "lr": "Logistic Regression",
    "svm": "SVM",
    "dt": "Decision Tree",
}


class PredictPipeline:
    """Loads pickled preprocessor & models (from artifacts/, falling back to models/)."""

    def __init__(self):
        try:
            self.models = {}
            if (ARTIFACTS_DIR / "preprocessor.pkl").exists():
                self.preprocessor = load_object(ARTIFACTS_DIR / "preprocessor.pkl")
                self.feature_names = pd.read_csv(ARTIFACTS_DIR / "feature_names.csv")["feature"].tolist()
                for key in MODEL_NAMES:
                    pkl_path = ARTIFACTS_DIR / f"{key}_model.pkl"
                    if pkl_path.exists():
                        self.models[key] = load_object(pkl_path)
                logger.info("Loaded pickled preprocessor and models from artifacts/")
            else:
                self.preprocessor = joblib.load(MODELS_DIR / "preprocessor.joblib")
                self.feature_names = pd.read_csv(MODELS_DIR / "feature_names.csv")["feature"].tolist()
                joblib_map = {
                    "rf": "ckd_random_forest_tuned.joblib",
                    "xgb": "ckd_xgboost_tuned.joblib",
                    "lr": "ckd_logistic_regression_tuned.joblib",
                    "svm": "ckd_svm_tuned.joblib",
                    "dt": "ckd_decision_tree_tuned.joblib",
                }
                for key, fname in joblib_map.items():
                    self.models[key] = joblib.load(MODELS_DIR / fname)
                logger.info("Loaded fallback models from models/")

            self.explainers = {
                k: shap.TreeExplainer(self.models[k])
                for k in ("rf", "xgb", "dt")
                if k in self.models
            }
        except Exception as e:
            raise CKDException(e, sys)

    def _compute_shap(self, model_key: str, X_proc: np.ndarray) -> tuple[list[float], float]:
        if model_key not in self.explainers:
            return [0.0] * len(self.feature_names), 0.5

        explainer = self.explainers[model_key]
        sv = explainer.shap_values(X_proc)
        if isinstance(sv, list):
            sv = sv[1]
        sv = np.array(sv)
        if sv.ndim == 3:
            sv = sv[:, :, 1]
        shap_vals = sv[0].ravel().tolist()
        bv = explainer.expected_value
        base_value = float(bv[1]) if isinstance(bv, (list, np.ndarray)) else float(bv)
        return shap_vals, base_value

    def predict(self, input_dict: dict, model_key: str = "rf") -> dict:
        if model_key not in self.models:
            raise ValueError(f"Invalid model '{model_key}'")

        X_proc = self.preprocessor.transform(pd.DataFrame([input_dict]))
        model = self.models[model_key]

        prediction = int(model.predict(X_proc)[0])
        probability = float(model.predict_proba(X_proc)[0][1])
        shap_vals, base_value = self._compute_shap(model_key, X_proc)

        return {
            "prediction": prediction,
            "probability": probability,
            "model": model_key,
            "shap_values": shap_vals,
            "base_value": base_value,
            "feature_names": self.feature_names,
        }

    def predict_all(self, input_dict: dict) -> dict:
        X_proc = self.preprocessor.transform(pd.DataFrame([input_dict]))
        results = []

        for key in MODEL_NAMES:
            model = self.models.get(key)
            if not model:
                continue
            pred = int(model.predict(X_proc)[0])
            prob = float(model.predict_proba(X_proc)[0][1])
            shap_vals, _ = self._compute_shap(key, X_proc)
            results.append({
                "key": key,
                "model": MODEL_NAMES[key],
                "prediction": pred,
                "probability": round(prob * 100, 1),
                "shap_values": shap_vals,
            })

        ckd_votes = sum(1 for r in results if r["prediction"] == 1)
        avg_prob = sum(r["probability"] for r in results) / len(results) if results else 0

        return {
            "results": results,
            "feature_names": self.feature_names,
            "consensus": "CKD" if ckd_votes > len(results) / 2 else "No CKD",
            "consensus_probability": round(avg_prob, 1),
            "ckd_votes": ckd_votes,
            "total_models": len(results),
        }
