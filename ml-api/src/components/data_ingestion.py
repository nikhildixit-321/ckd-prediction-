import os
import sys
from dataclasses import dataclass
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from src.exception import CKDException
from src.logger import get_logger

logger = get_logger(__name__)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent


@dataclass
class DataIngestionConfig:
    source_data_path: Path = ROOT_DIR / "data" / "ckd_cleaned.csv"
    artifacts_dir: Path = ROOT_DIR / "artifacts"
    raw_data_path: Path = ROOT_DIR / "artifacts" / "raw.csv"
    train_data_path: Path = ROOT_DIR / "artifacts" / "train.csv"
    test_data_path: Path = ROOT_DIR / "artifacts" / "test.csv"


class DataIngestion:
    def __init__(self, config: DataIngestionConfig | None = None):
        self.config = config or DataIngestionConfig()

    def initiate_data_ingestion(self) -> tuple[Path, Path]:
        logger.info("Starting Data Ingestion")
        try:
            df = pd.read_csv(self.config.source_data_path)
            logger.info(f"Loaded dataset with shape {df.shape}")

            os.makedirs(self.config.artifacts_dir, exist_ok=True)
            df.to_csv(self.config.raw_data_path, index=False)

            train_df, test_df = train_test_split(
                df, test_size=0.2, random_state=42, stratify=df["classification"]
            )
            train_df.to_csv(self.config.train_data_path, index=False)
            test_df.to_csv(self.config.test_data_path, index=False)

            logger.info(
                f"Data Ingestion complete: train={train_df.shape}, test={test_df.shape}"
            )
            return self.config.train_data_path, self.config.test_data_path
        except Exception as e:
            raise CKDException(e, sys)
