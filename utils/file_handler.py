import json
import os
from typing import Any, List
from utils.logger import logger


def ensure_output_dirs():
    for d in ["output", "logs"]:
        os.makedirs(d, exist_ok=True)


def save_json(data: List[Any], filepath: str) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    try:
        serializable = []
        for item in data:
            if hasattr(item, "model_dump"):
                serializable.append(item.model_dump())
            elif isinstance(item, dict):
                serializable.append(item)
            else:
                serializable.append(str(item))

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2, ensure_ascii=False)

        logger.debug(f"Saved {len(serializable)} records to {filepath}")
    except Exception as e:
        logger.error(f"Failed to save JSON to {filepath}: {e}")
        raise


def load_json(filepath: str) -> List[Any]:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.debug(f"Loaded {len(data)} records from {filepath}")
        return data
    except FileNotFoundError:
        logger.warning(f"File not found: {filepath}")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {filepath}: {e}")
        return []