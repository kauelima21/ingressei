from source.support.via_cep import ViaCep


class Address:
    def __init__(self, cep: str) -> None:
        self.cep = cep
        self.street = ""
        self.district = ""
        self.city = ""
        self.state = ""

        self._find_address()

    def _find_address(self):
        address = ViaCep().find_address(self.cep)
        self.street = address["street"]
        self.district = address["district"]
        self.city = address["city"]
        self.state = address["state"]

    @property
    def full_address(self):
        return f"{self.street}, {self.district} - {self.city}/{self.state}"

    def data(self):
        return {
            "street": self.street,
            "district": self.district,
            "city": self.city,
            "state": self.state,
            "cep": self.cep,
        }

    def __str__(self):
        return str(self.to_dict())
