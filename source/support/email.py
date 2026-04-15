from sesmailer import SESMailer

from source.core.constants import CONF_MAIL_SENDER
from source.support.helpers import is_valid_email
from source.support.queue import Queue


class Email:
    def __init__(self) -> None:
        self._mail = SESMailer()
        self._data = dict()
        self._error = None

    def bootstrap(self, subject: str, body: str, recipient_email: str, recipient_name: str):
        self._data["subject"] = subject
        self._data["body"] = body
        self._data["recipient_email"] = recipient_email
        self._data["recipient_name"] = recipient_name
        return self

    def send(self, from_email: str = CONF_MAIL_SENDER["address"], from_name: str = CONF_MAIL_SENDER["name"]) -> bool:
        if not self._validate_fields():
            return False

        if not is_valid_email(from_email):
            self._error = Exception("O e-mail de destinatário não é válido")
            return False

        try:
            self._mail.is_html(True)
            self._mail.Subject = self._data["subject"]
            self._mail.Body = self._data["body"]
            self._mail.add_address(self._data["recipient_email"], self._data["recipient_name"])
            self._mail.set_from(from_email, from_name)

            self._mail.send()

            return True

        except Exception as exception:
            self._error = exception
            return False

    def queue(self, from_email: str = CONF_MAIL_SENDER["address"], from_name: str = CONF_MAIL_SENDER["name"]) -> bool:
        if not self._validate_fields():
            return False

        try:
            Queue().insert({**self._data, "from_email": from_email, "from_name": from_name})
            return True

        except Exception as exception:
            self._error = exception
            return False

    def error(self) -> Exception | None:
        return self._error

    def _validate_fields(self) -> bool:
        if not self._data:
            self._error = Exception("Erro ao enviar, favor verifique os dados")
            return False

        if not is_valid_email(self._data["recipient_email"]):
            self._error = Exception("O e-mail de remetente não é válido")
            return False

        return True
