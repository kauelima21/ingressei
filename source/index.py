import os

from dynolayer import DynoLayer
from router import Router

from source.controllers.app import App
from source.controllers.auth import Auth
from source.core.middlewares import ErrorMiddleware

DynoLayer.configure(
    timestamp_format="iso",
    auto_id_table=os.getenv("SEQUENCES_TABLE"),
)


def handler(event, _):
    router = Router()

    router.group("auth", ErrorMiddleware)

    router.post("/sign-in", Auth.sign_in)
    router.post("/sign-up", Auth.sign_up)
    router.post("/confirm", Auth.confirm)
    router.post("/refresh", Auth.refresh)

    router.group("events", ErrorMiddleware)

    router.get("", App.index)
    router.post("", App.store)
    router.get("/{event_id}", App.show)
    router.post("/{event_id}/subscribe", App.subscribe)

    # EVENT OWNER
    router.get("/{event_id}/subscribers", App.subscribers)
    router.get("/{event_id}/subscribers/export", App.export)

    # IMAGE UPLOAD
    router.post("/{event_id}/uploads", App.uploads)

    return router.dispatch(event)
