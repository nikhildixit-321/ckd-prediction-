from src.components.data_ingestion import DataIngestion
from src.components.data_transformation import DataTransformation
from src.components.data_validation import DataValidation
from src.components.model_trainer import ModelTrainer
from src.logger import get_logger

logger = get_logger(__name__)


def run_training_pipeline() -> dict:
    """Execute full ML pipeline: Ingestion -> Validation -> Transformation -> Trainer."""
    logger.info("=== CKD Training Pipeline Started ===")

    train_path, test_path = DataIngestion().initiate_data_ingestion()
    DataValidation().validate_dataset(train_path, test_path)
    X_train, X_test, y_train, y_test, _ = DataTransformation().initiate_data_transformation(
        train_path, test_path
    )
    summary = ModelTrainer().initiate_model_trainer(X_train, X_test, y_train, y_test)

    logger.info(f"=== CKD Training Pipeline Completed: {summary} ===")
    return summary
