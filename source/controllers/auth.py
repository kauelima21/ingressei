from router.contracts.http import Request, Response

from source.contracts.auth import SignUpDTO, ConfirmSignUpDTO, SignInDTO, RefreshTokenDTO
from source.core.exceptions import ValidationException, NotFoundException
from source.models.user import User
from source.support.authentication import Authentication
from source.support.helpers import passwords_match, load_schema


class Auth:
    @staticmethod
    def sign_in(req: Request, res: Response):
        data = load_schema(SignInDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        auth = Authentication().sign_in(data.email, data.password)
        if auth.error():
            raise ValidationException(str(auth.error()))

        return res.json({
            "access_token": auth.id_token,
            "refresh_token": auth.refresh_token,
            "expires_in": auth.expires_in,
        })

    @staticmethod
    def sign_up(req: Request, res: Response):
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

        auth = Authentication().sign_up(user.email, password, {"user_id": user.id, "first_name": user.first_name})
        if auth.error():
            user.destroy()
            raise ValidationException(str(auth.error()))

        user.external_id = auth.user_sub
        user.save()
        if user.fail():
            user.destroy()
            Authentication().delete_user(user.email)
            raise ValidationException("Erro ao finalizar o cadastro, tente novamente.")

        return res.status(201).json({"id": user.id})

    @staticmethod
    def confirm(req: Request, res: Response):
        data = load_schema(ConfirmSignUpDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        auth = Authentication()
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

    @staticmethod
    def refresh(req: Request, res: Response):
        data = load_schema(RefreshTokenDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        auth = Authentication().refresh(data.refresh_token)
        if auth.error():
            raise ValidationException(str(auth.error()))

        return res.json({
            "access_token": auth.id_token,
            "expires_in": auth.expires_in,
        })
