import logging
import time

from fastapi import Request
from fastapi.responses import JSONResponse

logger = logging.getLogger("finsight")


async def log_request(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(f"{request.method} {request.url.path} {response.status_code} {duration:.3f}s")
    return response
