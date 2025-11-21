from typing import Any, Dict, List


def send_response(
    data: Any = None, message: str = "Success", status_code: int = 200
) -> Dict[str, Any]:
    """Send standardized API response."""
    return {"success": status_code < 400, "message": message, "data": data}


def send_error(message: str = "Error", status_code: int = 400) -> Dict[str, Any]:
    """Send standardized error response."""
    return send_response(None, message, status_code)


def paginate(data: List[Any], page: int, limit: int, total: int) -> Dict[str, Any]:
    """Create paginated response structure."""
    total_pages: int = (total + limit - 1) // limit
    return {
        "data": data,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
    }
