import json
import logging

from source.support.email import Email

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def handler(event, _):
    failures = []

    for record in event["Records"]:
        try:
            data = json.loads(record["body"])

            mail = Email()
            email_sent = mail.bootstrap(
                data["subject"],
                data["body"],
                data["recipient_email"],
                data["recipient_name"]
            ).send(data["from_email"], data["from_name"])

            if not email_sent:
                raise Exception(mail.error())

        except Exception as exception:
            logger.error(f"Record {record['messageId']}: {exception}")
            failures.append({"itemIdentifier": record["messageId"]})

    return {"batchItemFailures": failures}
