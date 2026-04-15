import json
import uuid
from datetime import datetime, timezone

from dynolayer import DynoLayer

from source.core.constants import SESSIONS_TABLE

SESSION_TTL = 604800  # 7 dias


class Session(DynoLayer):
    raise_on_error = False

    def __init__(self) -> None:
        super().__init__(
            SESSIONS_TABLE,
            ["user_id"],
        )

    @classmethod
    def create_for_user(cls, user_id: int):
        session = cls()
        session.id = str(uuid.uuid4())
        session.user_id = user_id
        session.expires_at = int(datetime.now(timezone.utc).timestamp()) + SESSION_TTL
        session.save()
        return session

    @classmethod
    def find_by_id(cls, session_id: str):
        session = cls.get_item({"id": session_id})
        if not session:
            return None

        now = int(datetime.now(timezone.utc).timestamp())
        if session.expires_at and int(session.expires_at) < now:
            session.destroy()
            return None

        return session

    def renew(self):
        self.expires_at = int(datetime.now(timezone.utc).timestamp()) + SESSION_TTL
        self.save()

    def set_flash(self, message: str, flash_type: str = "success"):
        self.flash = json.dumps({"message": message, "type": flash_type})
        self.save()

    def get_flash(self) -> dict | None:
        raw = self.flash
        if not raw:
            return None

        self.flash = None
        self.save()
        return json.loads(raw)

    def revoke(self):
        self.destroy()