"""
Utility functions for KERI Honey Producer POC
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import hashlib


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent.parent


def get_credentials_dir() -> Path:
    """Get the credentials directory, create if it doesn't exist."""
    cred_dir = get_project_root() / "credentials"
    cred_dir.mkdir(exist_ok=True)
    return cred_dir


def get_identities_dir() -> Path:
    """Get the identities directory, create if it doesn't exist."""
    id_dir = get_project_root() / "identities"
    id_dir.mkdir(exist_ok=True)
    return id_dir


def get_logs_dir() -> Path:
    """Get the logs directory, create if it doesn't exist."""
    log_dir = get_project_root() / "logs"
    log_dir.mkdir(exist_ok=True)
    return log_dir


def save_json(data: Dict[Any, Any], filepath: Path) -> None:
    """
    Save data as JSON file.

    Args:
        data: Dictionary to save
        filepath: Path to save the file
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def load_json(filepath: Path) -> Dict[Any, Any]:
    """
    Load JSON file.

    Args:
        filepath: Path to the JSON file

    Returns:
        Dictionary containing the JSON data
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_batch_id(producer_id: str, date: str) -> str:
    """
    Generate a unique batch ID.

    Args:
        producer_id: Producer identifier
        date: Harvest date

    Returns:
        Unique batch identifier
    """
    timestamp = datetime.now().isoformat()
    data = f"{producer_id}-{date}-{timestamp}"
    hash_value = hashlib.sha256(data.encode()).hexdigest()[:12]
    return f"BATCH-{hash_value.upper()}"


def validate_date(date_str: str) -> bool:
    """
    Validate date string in ISO format (YYYY-MM-DD).

    Args:
        date_str: Date string to validate

    Returns:
        True if valid, False otherwise
    """
    try:
        datetime.fromisoformat(date_str)
        return True
    except ValueError:
        return False


def format_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.utcnow().isoformat() + "Z"


def calculate_content_hash(content: Dict[Any, Any]) -> str:
    """
    Calculate SHA-256 hash of content.

    Args:
        content: Dictionary to hash

    Returns:
        Hexadecimal hash string
    """
    json_str = json.dumps(content, sort_keys=True)
    return hashlib.sha256(json_str.encode()).hexdigest()


def ensure_directory(path: Path) -> None:
    """
    Ensure directory exists, create if it doesn't.

    Args:
        path: Directory path
    """
    path.mkdir(parents=True, exist_ok=True)


def get_config() -> Dict[str, Any]:
    """
    Load configuration from environment or defaults.

    Returns:
        Configuration dictionary
    """
    return {
        "keri_network": os.getenv("KERI_NETWORK", "local"),
        "witness_urls": os.getenv("KERI_WITNESSES", "").split(",") if os.getenv("KERI_WITNESSES") else [],
        "credential_schema_version": os.getenv("SCHEMA_VERSION", "1.0.0"),
        "default_validity_days": int(os.getenv("CREDENTIAL_VALIDITY_DAYS", "365")),
    }


class Logger:
    """Simple logger for POC purposes."""

    def __init__(self, name: str):
        self.name = name
        self.log_dir = get_logs_dir()
        self.log_file = self.log_dir / f"{name}.log"

    def log(self, level: str, message: str) -> None:
        """Write log message."""
        timestamp = format_timestamp()
        log_entry = f"[{timestamp}] [{level}] {message}\n"

        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)

        # Also print to console
        print(f"[{level}] {message}")

    def info(self, message: str) -> None:
        """Log info message."""
        self.log(level="INFO", message=message)

    def error(self, message: str) -> None:
        """Log error message."""
        self.log(level="ERROR", message=message)

    def warning(self, message: str) -> None:
        """Log warning message."""
        self.log(level="WARNING", message=message)

    def debug(self, message: str) -> None:
        """Log debug message."""
        self.log(level="DEBUG", message=message)
