import os

from dynolayer import DynoLayer
from router import Router

from source.core.middlewares import ErrorMiddleware, SessionMiddleware

DynoLayer.configure(
    timestamp_format="iso",
    auto_id_table=os.getenv("SEQUENCES_TABLE"),
)


def handler(event, _):
    router = Router()

    # --- WEB ---
    router.group(None, ErrorMiddleware)
    router.namespace("source.controllers.web")

    router.get("/", "Web:index")
    router.get("/events/{event_id}/view", "Web:show")

    # --- AUTH ---
    router.group("auth", ErrorMiddleware)
    router.namespace("source.controllers.auth")

    router.get("/login", "Auth:login")
    router.get("/register", "Auth:register")
    router.get("/confirm", "Auth:confirm_page")
    router.post("/sign-in", "Auth:sign_in")
    router.post("/sign-up", "Auth:sign_up")
    router.post("/confirm", "Auth:confirm")
    router.get("/logout", "Auth:logout")

    # --- APP ---
    router.group("events", [ErrorMiddleware, SessionMiddleware])
    router.namespace("source.controllers.app")

    router.get("", "App:index")
    router.get("/create", "App:create")
    router.get("/{event_id}", "App:show")
    router.post("", "App:store")
    router.post("/{event_id}/subscribe", "App:subscribe")
    router.get("/{event_id}/subscribers/export", "App:export")
    router.post("/{event_id}/uploads", "App:uploads")

    return router.dispatch(event)
