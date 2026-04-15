from uploader import Image

from source.core.constants import S3_BUCKET


class Upload:
    @staticmethod
    def image(body: bytes, name: str, bucket: str = S3_BUCKET, prefix: str = "") -> str:
        return Image(bucket, prefix).upload(body, name, auto_generate_key=False)
