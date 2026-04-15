import boto3
from botocore.exceptions import ClientError

from source.core.constants import COGNITO_CLIENT_ID, COGNITO_USER_POOL_ID


class Authentication:
    def __init__(self) -> None:
        self._client = boto3.client("cognito-idp")
        self._error = None
        self.user_sub = None
        self.access_token = None
        self.id_token = None
        self.refresh_token = None
        self.expires_in = None
        self._user_attr = None

    def sign_in(self, email: str, password: str):
        try:
            response = self._client.initiate_auth(
                ClientId=COGNITO_CLIENT_ID,
                AuthFlow="USER_PASSWORD_AUTH",
                AuthParameters={"USERNAME": email, "PASSWORD": password},
            )
            auth_result = response["AuthenticationResult"]
            self.access_token = auth_result["AccessToken"]
            self.id_token = auth_result["IdToken"]
            self.refresh_token = auth_result["RefreshToken"]
            self.expires_in = auth_result["ExpiresIn"]

        except ClientError as exception:
            self._error = exception

        return self

    def sign_up(self, email: str, password: str, user_attr: dict):
        try:
            parsed_user_attributes = [
                {"Name": f"custom:{key}", "Value": str(value)} for key, value in user_attr.items()
            ]

            response = self._client.sign_up(
                ClientId=COGNITO_CLIENT_ID,
                Username=email,
                Password=password,
                UserAttributes=parsed_user_attributes,
            )
            self.user_sub = response["UserSub"]

        except ClientError as exception:
            self._error = exception

        return self

    def confirm_account(self, email: str, code: str):
        try:
            self._client.confirm_sign_up(
                ClientId=COGNITO_CLIENT_ID,
                Username=email,
                ConfirmationCode=code
            )

        except ClientError as exception:
            self._error = exception

        return self

    def refresh(self, refresh_token: str):
        try:
            response = self._client.initiate_auth(
                ClientId=COGNITO_CLIENT_ID,
                AuthFlow="REFRESH_TOKEN_AUTH",
                AuthParameters={
                    "REFRESH_TOKEN": refresh_token
                }
            )
            auth_result = response["AuthenticationResult"]
            self.access_token = auth_result["AccessToken"]
            self.id_token = auth_result["IdToken"]
            self.expires_in = auth_result["ExpiresIn"]

        except ClientError as exception:
            self._error = exception

        return self

    def error(self) -> None | ClientError:
        return self._error

    def delete_user(self, email: str):
        try:
            self._client.admin_delete_user(
                UserPoolId=COGNITO_USER_POOL_ID,
                Username=email
            )
        except ClientError as exception:
            self._error = exception

        return self

    def find_user(self, email: str):
        try:
            response = self._client.admin_get_user(
                UserPoolId=COGNITO_USER_POOL_ID,
                Username=email
            )
            self._user_attr = response["UserAttributes"]

        except ClientError as exception:
            self._error = exception

        return self

    def user_attributes(self) -> dict:
        transformed_attr = {}
        for attr in self._user_attr:
            transformed_attr[attr["Name"].replace("custom:", "")] = attr["Value"]

        return transformed_attr
