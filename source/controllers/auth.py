from router.contracts.http import Request, Response

from source.contracts.auth import SignUpDTO, ConfirmSignUpDTO, SignInDTO, RefreshTokenDTO
from source.core.controller import Controller
from source.core.exceptions import ValidationException, NotFoundException
from source.models.auth import Auth as AuthModel
from source.models.session import Session, SESSION_TTL
from source.models.user import User
from source.support.helpers import passwords_match, load_schema


class Auth(Controller):
    def __init__(self) -> None:
        super().__init__()

    # --- PAGES ---

    def login(self, req: Request, res: Response):
        return res.html(self.render(req,"web/login.html"))

    def register(self, req: Request, res: Response):
        return res.html(self.render(req,"web/register.html"))

    def confirm_page(self, req: Request, res: Response):
        return res.html(self.render(req,"web/confirm.html"))

    # --- API ---

    def sign_in(self, req: Request, res: Response):
        data = load_schema(SignInDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        auth = AuthModel().sign_in(data.email, data.password)
        if auth.error():
            raise ValidationException(str(auth.error()))

        user_from_cognito = auth.find_user(data.email).user_attributes()
        user_id = int(user_from_cognito["user_id"])

        session = Session.create_for_user(user_id)
        if session.fail():
            raise ValidationException(f"Erro ao criar sessão: {session.fail().message}")

        return (res
                .cookie(f"session_id={session.id}; Path=/; Max-Age={SESSION_TTL}; SameSite=Lax; Secure; HttpOnly")
                .json({"message": "Login realizado com sucesso."}))

    def sign_up(self, req: Request, res: Response):
        data = load_schema(SignUpDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        password = data.password
        if not passwords_match(password, data.password_confirm):
            raise ValidationException("As senhas não conferem.")

        password_errors = User.validate_password(password)
        if password_errors:
            raise ValidationException("A senha informada é invalida.", password_errors)

        user = User()
        user.first_name = data.first_name
        user.last_name = data.last_name
        user.email = data.email
        user.status = "pending"
        user.save()
        if user.fail():
            raise ValidationException(user.fail().message)

        auth = AuthModel().sign_up(user.email, password, {"user_id": user.id, "first_name": user.first_name})
        if auth.error():
            user.destroy()
            raise ValidationException(str(auth.error()))

        user.external_id = auth.user_sub
        user.save()
        if user.fail():
            user.destroy()
            AuthModel().delete_user(user.email)
            raise ValidationException("Erro ao finalizar o cadastro, tente novamente.")

        return res.status(201).json({"id": user.id})

    def confirm(self, req: Request, res: Response):
        data = load_schema(ConfirmSignUpDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        auth = AuthModel()
        auth.confirm_account(data.email, data.code)
        if auth.error():
            raise ValidationException(str(auth.error()))

        user_from_cognito = auth.find_user(data.email).user_attributes()
        user_id = user_from_cognito["user_id"]

        user = User.get_item({"id": int(user_id)})
        if not user:
            raise NotFoundException("Usuário não encontrado.")

        user.status = "confirmed"
        user.save()
        if user.fail():
            raise ValidationException("Erro ao confirmar o usuário, tente novamente.")

        return res.status(204).send(None)

    def logout(self, req: Request, res: Response):
        cookie_header = req.headers.get("cookie", "")
        cookies = dict(
            pair.strip().split("=", 1)
            for pair in cookie_header.split(";")
            if "=" in pair
        )

        session_id = cookies.get("session_id")
        if session_id:
            session = Session.find_by_id(session_id)
            if session:
                session.revoke()

        return (res
                .status(302)
                .cookie("session_id=; Path=/; Max-Age=0; HttpOnly")
                .set("Location", "/auth/login")
                .send(""))
