from django.conf import settings
from django.core.exceptions import RequestDataTooBig
from django.core.files.uploadhandler import FileUploadHandler


class LimitedUploadHandler(FileUploadHandler):
    """Bound streamed multipart file bytes before buffering or writing to disk."""

    def __init__(self, request=None):
        super().__init__(request)
        self.received = 0

    def receive_data_chunk(self, raw_data, start):
        self.received += len(raw_data)
        if self.received > settings.MAX_IMAGE_UPLOAD_BYTES:
            raise RequestDataTooBig("Upload exceeds the configured size limit.")
        return raw_data

    def file_complete(self, file_size):
        return None
