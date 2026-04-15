import logging
from dataclasses import asdict

from router.contracts.http import Request, Response

from source.contracts.app import StoreEventDTO
from source.core.controller import Controller
from source.core.constants import S3_BUCKET
from source.core.exceptions import NotFoundException, ConflictException, ValidationException, ForbiddenException
from source.core.view import View

from source.models.auth import Auth
from source.models.event import Event
from source.models.subscription import Subscription
from source.models.user import User
from source.support.csv import Csv
from source.support.email import Email
from source.support.helpers import is_past_date, success_response, load_schema
from source.support.upload import Upload

logger = logging.getLogger(__name__)


class App(Controller):
    def __init__(self) -> None:
        super().__init__()

    # --- PAGES ---

    def index(self, req: Request, res: Response):
        user = Auth.user(req)

        created_events = (
            Event()
            .find("creator_id = :uid", uid=user.id)
            .index("creator-index")
            .fetch()
            .to_list()
        )

        user_subs = (
            Subscription()
            .find("user_id = :uid", uid=user.id)
            .index("user-index")
            .fetch()
            .to_list()
        )

        subscribed_events = []
        if user_subs:
            event_keys = [{"id": sub["event_id"]} for sub in user_subs]
            subscribed_events = [e.data() for e in Event.batch_find(event_keys)]

        return res.html(self.render(req,"app/events.html", {
            "user": user.data(),
            "created_events": created_events,
            "subscribed_events": subscribed_events,
        }))

    def create(self, req: Request, res: Response):
        return res.html(self.render(req,"app/event-create.html", {
            "user": Auth.user(req).data(),
        }))

    def show(self, req: Request, res: Response):
        user = Auth.user(req)

        event_id = int(req.params["event_id"])
        result = Event().find("id = :eid", eid=event_id).fetch()
        if result.count() == 0:
            raise NotFoundException("O evento informado não existe.")

        event = result.first()
        if event.creator_id != user.id:
            raise ForbiddenException("Você não tem acesso a este evento.")

        subscription = Subscription()
        subs_query = (
            subscription
            .find("event_id = :eid", eid=event_id)
            .index("event-index")
            .limit(10)
        )
        subscriptions = subs_query.fetch()
        last_key = subscription.last_evaluated_key()

        subs_list = subscriptions.to_list()
        subscribers = []
        if subs_list:
            user_keys = [{"id": sub["user_id"]} for sub in subs_list]
            users = User.batch_find(user_keys)
            users_map = {u.id: u for u in users}

            for sub in subs_list:
                u = users_map.get(sub["user_id"])
                if u:
                    subscribers.append({
                        "first_name": u.first_name,
                        "last_name": u.last_name,
                        "email": u.email,
                        "created_at": sub.get("created_at", ""),
                    })

        return res.html(self.render(req,"app/event-detail.html", {
            "user": user.data(),
            "event": event.data(),
            "subscribers": subscribers,
            "meta": {"total": subscription.find("event_id = :eid", eid=event_id).index("event-index").count(), "last_key": last_key},
        }))

    # --- API ---

    def store(self, req: Request, res: Response):
        data = load_schema(StoreEventDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        if is_past_date(data.date):
            raise ConflictException("O horário não pode ser anterior ao atual.")

        event_data = asdict(data)
        event_data["creator_id"] = Auth.user(req).id

        event = Event.create(event_data)
        if Event.fail():
            required_fields = Event.fail().details["required_fields"].split(", ")
            raise ValidationException(
                "Preencha os campos corretamente.",
                [{"field": field, "message": "Campo obrigatório"} for field in required_fields]
            )

        return res.status(201).json(success_response({"id": event.id}))

    def subscribe(self, req: Request, res: Response):
        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0 or is_past_date(event.first().date):
            raise NotFoundException("O Evento informado não existe ou expirou.")

        event = event.first()

        user = Auth.user(req)
        if event.creator_id == user.id:
            raise ConflictException("Não é possível se inscrever em eventos que você é o dono.")

        is_user_already_subscribed = (
            Subscription()
            .find("user_id = :uid AND event_id = :eid", uid=user.id, eid=event_id)
            .index("user-index")
            .fetch(True)
        )
        if is_user_already_subscribed.count() > 0:
            raise ConflictException("Você já está inscrito neste evento")

        subscription = Subscription()
        subscription.user_id = user.id
        subscription.event_id = event_id
        subscription.save()
        if subscription.fail():
            raise ValidationException("Erro ao realizar a inscrição, tente novamente.")

        body = View().render("email/subscribe.html", {
            "first_name": user.first_name,
            "event": {
                "title": event.title,
                "date": event.date,
                "address": f"{event.street}, {event.district} - {event.city}/{event.state}",
            }
        })

        email = Email().bootstrap(
            "Inscrição confirmada",
            body,
            user.email,
            user.first_name
        )

        if not email.queue():
            logger.error("Falha ao enfileirar email de inscrição: %s", email.error())

        return res.status(201).json(success_response({"id": subscription.id}))

    def export(self, req: Request, res: Response):
        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0:
            raise NotFoundException("O Evento informado não existe.")

        event = event.first()

        if event.creator_id != Auth.user(req).id:
            raise ForbiddenException("Você não pode exportar os inscritos deste evento.")

        subscriptions = (
            Subscription()
            .find("event_id = :eid", eid=event_id)
            .index("event-index")
            .fetch()
        )

        subs_list = subscriptions.to_list()
        user_keys = [{"id": sub["user_id"]} for sub in subs_list]
        users = User.batch_find(user_keys)
        users_map = {u.id: u for u in users}

        rows = []
        for sub in subs_list:
            u = users_map.get(sub["user_id"])
            if u:
                rows.append({
                    "nome": u.first_name,
                    "sobrenome": u.last_name,
                    "email": u.email,
                    "inscrito_em": sub.get("created_at", ""),
                })

        csv_file = Csv().generate(f"inscritos-evento-{event_id}.csv", rows)

        return (res
                .set("Content-Type", "text/csv")
                .set("Content-Disposition", f'attachment; filename="{csv_file["file_name"]}"')
                .send(csv_file["content"]))

    def uploads(self, req: Request, res: Response):
        file = req.files.get("file")
        if not file:
            raise ValidationException("Envie uma imagem para o banner do evento.")

        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0:
            raise ValidationException("O evento informado não existe.")

        event = event.first()

        if event.creator_id != Auth.user(req).id:
            raise ForbiddenException("Você não pode alterar o banner deste evento.")

        ext = file["filename"].rsplit(".", 1)[-1]
        s3_key = Upload.image(file["body"], f"banner.{ext}", prefix=f"events/{event_id}")

        event.image_url = f"https://{S3_BUCKET}.s3.amazonaws.com/{s3_key}"
        event.save()
        if event.fail():
            raise ValidationException("Erro ao salvar o banner do evento.")

        return res.json(success_response({"image_url": event.image_url}))
