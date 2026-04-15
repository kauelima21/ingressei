import json
import logging
from dataclasses import asdict
from urllib.parse import unquote

logger = logging.getLogger(__name__)

from router.contracts.http import Request, Response

from source.contracts.app import StoreEventDTO
from source.core.exceptions import NotFoundException, ConflictException, ValidationException, ForbiddenException
from source.core.view import View
from source.models.address import Address
from source.models.event import Event
from source.models.subscription import Subscription
from source.models.user import User
from source.support.csv import Csv
from source.support.email import Email
from source.core.constants import S3_BUCKET
from source.support.helpers import is_past_date, success_response, load_schema
from source.support.upload import Upload


class App:
    @staticmethod
    def index(req: Request, res: Response):
        limit = int(req.query["limit"]) if "limit" in req.query else 10
        last_page = req.query.get("last_page")
        event = Event()

        events_query = event.find().limit(limit)
        if last_page:
            last_page = json.loads(unquote(last_page))
            events_query = events_query.offset(last_page)

        events = events_query.fetch()
        last_key = event.last_evaluated_key()
        meta = {"last_key": last_key, "size": event.get_count(), "total": event.find().count()}
        return res.json(success_response(events.to_list(), meta))

    @staticmethod
    def show(req: Request, res: Response):
        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0:
            raise NotFoundException("O evento informado não foi encontrado.")

        return res.json(success_response(event.first().data()))

    @staticmethod
    def store(req: Request, res: Response):
        data = load_schema(StoreEventDTO, req.body)
        if not data:
            raise ValidationException("Preencha os campos corretamente.")

        if is_past_date(data.date):
            raise ConflictException("O horário não pode ser anterior ao atual.")

        event_data = asdict(data)
        event_data["creator_id"] = int(req.authenticated_user["custom:user_id"])

        # will be moved to a new endpoint
        address = Address(data.cep)
        event_data.update(address.data())

        event = Event.create(event_data)
        if Event.fail():
            required_fields = Event.fail().details["required_fields"].split(", ")
            raise ValidationException(
                "Preencha os campos corretamente.",
                [{"field": field, "message": "Campo obrigatório"} for field in required_fields]
            )

        return res.status(201).json(success_response({"id": event.id}))

    @staticmethod
    def subscribe(req: Request, res: Response):
        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0 or is_past_date(event.first().date):
            raise NotFoundException("O Evento informado não existe ou expirou.")

        event = event.first()

        user_id = int(req.authenticated_user["custom:user_id"])
        if event.creator_id == user_id:
            raise ConflictException("Não é possível se inscrever em eventos que você é o dono.")

        is_user_already_subscribed = (
            Subscription()
            .find("user_id = :uid AND event_id = :eid", uid=user_id, eid=event_id)
            .index("user-index")
            .fetch(True)
        )
        if is_user_already_subscribed.count() > 0:
            raise ConflictException("Você já está inscrito neste evento")

        user_first_name = req.authenticated_user["custom:first_name"]
        user_email = req.authenticated_user["email"]

        subscription = Subscription()
        subscription.user_id = user_id
        subscription.event_id = event_id
        subscription.save()
        if subscription.fail():
            raise ValidationException("Erro ao realizar a inscrição, tente novamente.")

        body = View().render("email/subscribe.html", {
            "first_name": user_first_name,
            "event": {
                "title": event.title,
                "date": event.date,
                "address": Address(event.cep).full_address,
            }
        })

        email = Email().bootstrap(
            "Inscrição confirmada",
            body,
            user_email,
            user_first_name
        )

        if not email.queue():
            logger.error("Falha ao enfileirar email de inscrição: %s", email.error())

        return res.status(201).json(success_response({"id": subscription.id}))

    @staticmethod
    def subscribers(req: Request, res: Response):
        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0:
            raise NotFoundException("O Evento informado não existe.")

        event = event.first()

        user_id = int(req.authenticated_user["custom:user_id"])
        if event.creator_id != user_id:
            raise ForbiddenException("Você não pode acessar a lista de inscritos deste evento.")

        limit = int(req.query["limit"]) if "limit" in req.query else 10
        last_page = req.query.get("last_page")
        subscription = Subscription()

        subscription_query = (subscription
                              .find("event_id = :eid", eid=event_id)
                              .limit(limit)
                              .index("event-index"))
        if last_page:
            subscription_query = subscription_query.offset(last_page)

        subscriptions = subscription_query.fetch()
        last_key = subscription.last_evaluated_key()
        meta = {"last_key": last_key, "size": subscription.get_count(), "total": subscription.find().count()}
        return res.json(success_response(subscriptions.to_list(), meta))

    @staticmethod
    def export(req: Request, res: Response):
        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0:
            raise NotFoundException("O Evento informado não existe.")

        event = event.first()

        user_id = int(req.authenticated_user["custom:user_id"])
        if event.creator_id != user_id:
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
        users_map = {user.id: user for user in users}

        rows = []
        for sub in subs_list:
            user = users_map.get(sub["user_id"])
            if user:
                rows.append({
                    "nome": user.first_name,
                    "sobrenome": user.last_name,
                    "email": user.email,
                    "inscrito_em": sub.get("created_at", ""),
                })

        csv_file = Csv().generate(f"inscritos-evento-{event_id}.csv", rows)

        return (res
                .set("Content-Type", "text/csv")
                .set("Content-Disposition", f'attachment; filename="{csv_file["file_name"]}"')
                .send(csv_file["content"]))

    @staticmethod
    def uploads(req: Request, res: Response):
        file = req.files.get("file")
        if not file:
            raise ValidationException("Envie uma imagem para o banner do evento.")

        event_id = int(req.params["event_id"])
        event = Event().find("id = :eid", eid=event_id).fetch()
        if event.count() == 0:
            raise ValidationException("O evento informado não existe.")

        event = event.first()

        user_id = int(req.authenticated_user["custom:user_id"])
        if event.creator_id != user_id:
            raise ForbiddenException("Você não pode alterar o banner deste evento.")

        ext = file["filename"].rsplit(".", 1)[-1]
        s3_key = Upload.image(file["body"], f"banner.{ext}", prefix=f"events/{event_id}")

        event.image_url = f"https://{S3_BUCKET}.s3.amazonaws.com/{s3_key}"
        event.save()
        if event.fail():
            raise ValidationException("Erro ao salvar o banner do evento.")

        return res.json(success_response({"image_url": event.image_url}))
