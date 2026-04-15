from dynolayer import DynoLayer
from dynolayer.exceptions import ValidationException as DynoValidationException

from source.core.constants import USERS_TABLE
from source.support.helpers import is_valid_email, validate_password


class User(DynoLayer):
    raise_on_error = False

    def __init__(self) -> None:
        super().__init__(
            USERS_TABLE,
            ["first_name", "last_name", "email", "status"],
            auto_id="numeric"
        )

    @staticmethod
    def validate_password(password: str) -> list[dict]:
        return validate_password(password)

    def save(self, condition=None) -> bool:
        if not self.email or not is_valid_email(self.email):
            raise DynoValidationException("O email informado é inválido.", field="email")

        return super().save(condition)
