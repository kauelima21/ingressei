from router.contracts.http import Request

from source.models.user import User
from source.support.authentication import Authentication


class Auth:
    def __init__(self) -> None:
        self._auth = Authentication()

    @staticmethod
    def user(req: Request) -> User:
        claims = req.authenticated_user
        auth_user_id = int(claims.get("custom:user_id", 0))
        return User.get_item({"id": auth_user_id})

    @staticmethod
    def try_user(req: Request) -> User | None:
        from source.models.session import Session

        cookie_header = req.headers.get("cookie", "")
        cookies = dict(
            pair.strip().split("=", 1)
            for pair in cookie_header.split(";")
            if "=" in pair
        )

        session_id = cookies.get("session_id")
        if not session_id:
            return None

        session = Session.find_by_id(session_id)
        if not session:
            return None

        return User.get_item({"id": int(session.user_id)})

    def sign_in(self, email: str, password: str):
        self._auth.sign_in(email, password)
        return self

    def sign_up(self, email: str, password: str, user_attr: dict):
        self._auth.sign_up(email, password, user_attr)
        return self

    def confirm_account(self, email: str, code: str):
        self._auth.confirm_account(email, code)
        return self

    def refresh(self, refresh_token: str):
        self._auth.refresh(refresh_token)
        return self

    def find_user(self, email: str):
        self._auth.find_user(email)
        return self

    def delete_user(self, email: str):
        self._auth.delete_user(email)
        return self

    def user_attributes(self) -> dict:
        return self._auth.user_attributes()

    def error(self):
        return self._auth.error()

    @property
    def user_sub(self):
        return self._auth.user_sub

    @property
    def id_token(self):
        return self._auth.id_token

    @property
    def refresh_token(self):
        return self._auth.refresh_token

    @property
    def expires_in(self):
        return self._auth.expires_in
