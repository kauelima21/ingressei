from dynolayer import DynoLayer

from source.core.constants import SUBSCRIPTIONS_TABLE


class Subscription(DynoLayer):
    raise_on_error = False

    def __init__(self) -> None:
        super().__init__(
            SUBSCRIPTIONS_TABLE,
            ["user_id", "event_id"],
            auto_id="numeric"
        )
