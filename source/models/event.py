from dynolayer import DynoLayer

from source.core.constants import EVENTS_TABLE


class Event(DynoLayer):
    raise_on_error = False

    def __init__(self) -> None:
        super().__init__(
            EVENTS_TABLE,
            ["title", "date", "creator_id", "cep"],
            fillable=[
                "title",
                "description",
                "date",
                "cep",
                "street",
                "district",
                "city",
                "state",
                "image_url",
                "creator_id"
            ],
            auto_id="numeric"
        )
