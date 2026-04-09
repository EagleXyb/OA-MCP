import re
from config import settings
from utils.logger import logger


def mask_sensitive(data: dict) -> dict:
    if not isinstance(data, dict):
        return data

    masked = {}
    for key, value in data.items():
        if key.lower() in settings.SENSITIVE_FIELDS and isinstance(value, str):
            masked[key] = _mask_value(value)
        elif isinstance(value, dict):
            masked[key] = mask_sensitive(value)
        elif isinstance(value, list):
            masked[key] = [
                mask_sensitive(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            masked[key] = value
    return masked


def _mask_value(value: str) -> str:
    if len(value) <= 4:
        return "****"
    return value[:2] + "****" + value[-2:]


def validate_token(token: str) -> bool:
    if not token or not token.strip():
        logger.warning("Empty token provided")
        return False
    return True


def sanitize_input(text: str) -> str:
    sanitized = re.sub(r"[;<>&|`$]", "", text)
    return sanitized.strip()
