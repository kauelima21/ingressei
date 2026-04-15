import json

import boto3

from source.core.constants import MAIL_QUEUE_URL


class Queue:
    def __init__(self):
        self._client = boto3.client("sqs")

    def insert(self, message: dict):
        return self._client.send_message(
            QueueUrl=MAIL_QUEUE_URL,
            MessageBody=json.dumps(message)
        )
