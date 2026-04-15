from router.contracts.http import Request, Response

from source.core.controller import Controller
from source.core.exceptions import NotFoundException
from source.models.auth import Auth
from source.models.event import Event
from source.models.subscription import Subscription


class Web(Controller):
    def __init__(self) -> None:
        super().__init__()

    def index(self, req: Request, res: Response):
        event = Event()
        events = event.find().limit(9).fetch()
        last_key = event.last_evaluated_key()
        meta = {"last_key": last_key, "total": event.find().count()}

        user = Auth.try_user(req)

        return res.html(self._view.render("web/home.html", {
            "user": user.data() if user else None,
            "events": events.to_list(),
            "meta": meta,
        }))

    def show(self, req: Request, res: Response):
        event_id = int(req.params["event_id"])
        result = Event().find("id = :eid", eid=event_id).fetch()
        if result.count() == 0:
            raise NotFoundException("O evento informado não foi encontrado.")

        user = Auth.try_user(req)
        event = result.first()
        is_subscribed = False
        is_owner = False

        if user:
            is_owner = event.creator_id == user.id
            if not is_owner:
                is_subscribed = (
                    Subscription()
                    .find("user_id = :uid AND event_id = :eid", uid=user.id, eid=event_id)
                    .index("user-index")
                    .fetch(True)
                    .count() > 0
                )

        return res.html(self._view.render("web/event.html", {
            "user": user.data() if user else None,
            "event": event.data(),
            "is_subscribed": is_subscribed,
            "is_owner": is_owner,
        }))
