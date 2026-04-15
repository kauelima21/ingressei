import csv
import io


class Csv:
    def __init__(self) -> None:
        self._buffer = io.StringIO()

    def generate(self, file_name: str, data: list[dict]) -> dict:
        if not data:
            return {"file_name": file_name, "content": ""}

        writer = csv.DictWriter(self._buffer, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

        return {
            "file_name": file_name,
            "content": self._buffer.getvalue(),
        }