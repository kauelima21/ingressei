from dataclasses import dataclass


@dataclass(frozen=True)
class SignUpDTO:
    first_name: str
    last_name: str
    email: str
    password: str
    password_confirm: str


@dataclass(frozen=True)
class SignInDTO:
    email: str
    password: str


@dataclass(frozen=True)
class ConfirmSignUpDTO:
    email: str
    code: str


@dataclass(frozen=True)
class RefreshTokenDTO:
    refresh_token: str
