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


class SessionMiddleware:
    def __new__(cls, req: Request, res: Response, next_fn: Callable):
        from source.models.session import Session

        cookie_header = req.headers.get("cookie", "")
        cookies = dict(
            pair.strip().split("=", 1)
            for pair in cookie_header.split(";")
            if "=" in pair
        )

        session_id = cookies.get("session_id")
        if not session_id:
            return res.status(302).set("Location", "/auth/login").send("")

        session = Session.find_by_id(session_id)
        if not session:
            return (res
                    .status(302)
                    .set("Location", "/auth/login")
                    .cookie("session_id=; Path=/; Max-Age=0; HttpOnly")
                    .send(""))

        req.authenticated_user = {"custom:user_id": str(session.user_id)}
        req.session = session
        req.flash = session.get_flash()

        result = next_fn(req, res)

        session.renew()

        return result