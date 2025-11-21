import time
from typing import Any, Callable

from fastapi import Request

from src.utils.logger import logger


async def log_requests(request: Request, call_next: Callable) -> Any:
    """Log all incoming requests."""

    start_time: float = time.time()
    response = await call_next(request)
    process_time: float = (time.time() - start_time) * 1000
    logger.info(
        f"{request.method} {request.url.path} {response.status_code} - {process_time:.2f}ms",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "process_time": f"{process_time:.2f}ms",
            "client_ip": request.client.host,
        },
    )
    return response
