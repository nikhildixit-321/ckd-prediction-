import os
import pickle
import sys
from pathlib import Path
from src.exception import CKDException


def save_object(file_path: str | Path, obj: object) -> None:
    """Save any Python object (model, preprocessor, etc.) as a pickle file."""
    try:
        path = Path(file_path)
        os.makedirs(path.parent, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(obj, f)
    except Exception as e:
        raise CKDException(e, sys)


def load_object(file_path: str | Path) -> object:
    """Load a pickled Python object from disk."""
    try:
        with open(file_path, "rb") as f:
            return pickle.load(f)
    except Exception as e:
        raise CKDException(e, sys)
