from dataclasses import dataclass


@dataclass(frozen=True)
class StoreEventDTO:
    title: str
    date: str
    cep: str
    description: str = ""
    street: str = ""
    district: str = ""
    city: str = ""
    state: str = ""
    image_url: str = ""
