from urllib.parse import quote

from django.conf import settings
from storages.backends.s3 import S3Storage


class PublicS3Storage(S3Storage):
    """Write through S3; read through Supabase's public bucket endpoint."""

    def url(self, name, parameters=None, expire=None, http_method=None):
        return f"{settings.S3_PUBLIC_BASE_URL}/{quote(name.lstrip('/'), safe='/')}"
