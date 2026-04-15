import requests

from typing import Literal


class ViaCep:
    def __init__(self, return_type: Literal["json", "xml"] = "json") -> None:
        self.base_url = "https://viacep.com.br/ws"
        self.return_type = return_type
        self._endpoint = ""

    def find_address(self, cep: str) -> dict:
        self._endpoint = f"{self.base_url}/{cep}/{self.return_type}"
        address = self._get()

        return {
            "street": address.get("logradouro"),
            "district": address.get("bairro"),
            "city": address.get("localidade"),
            "state": address.get("uf"),
            "cep": address.get("cep"),
        }

    def _get(self):
        response = requests.get(self._endpoint)
        response.raise_for_status()

        data = response.json()
        if data.get("erro"):
            raise ValueError("CEP inválido")

        return data
