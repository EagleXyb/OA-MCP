from typing import Any, Optional
from utils.logger import logger


def success_response(
    data: Any = None,
    pagination: Optional[dict] = None,
) -> dict:
    response = {
        "success": True,
        "data": data,
        "pagination": pagination,
        "error": None,
    }
    return response


def error_response(
    error: str,
    suggestion: Optional[str] = None,
    code: Optional[str] = None,
) -> dict:
    error_info = {
        "message": error,
    }
    if suggestion:
        error_info["suggestion"] = suggestion
    if code:
        error_info["code"] = code

    logger.error(f"Error: {error}" + (f" | Suggestion: {suggestion}" if suggestion else ""))

    return {
        "success": False,
        "data": None,
        "pagination": None,
        "error": error_info,
    }


def build_pagination(total: int, limit: int, offset: int) -> dict:
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total,
    }
