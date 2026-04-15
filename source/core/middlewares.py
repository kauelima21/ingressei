import logging
from typing import Callable

from router.contracts.http import Request, Response

from source.core.exceptions import AppException

logger = logging.getLogger()
logger.setLevel(logging.ERROR)

class ErrorMiddleware:
    def __new__(cls, req: Request, res: Response, next_fn: Callable):
        try:
            return next_fn(req, res)
        except AppException as exception:
            return res.status(exception.status_code).json(exception.to_response())
        except Exception as exception:
            logger.error(exception)
            raise exception
