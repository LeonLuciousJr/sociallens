import importlib
import uuid
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import serializers

from app.models.post import post_media_upload_to
from app.routes.media_views import ImageUploadSerializer
from app.routes.post_views import CreatePostSerializer
from app.validators import validate_image_size
from config.storage import PublicS3Storage
from app.upload_handlers import LimitedUploadHandler
from django.core.exceptions import RequestDataTooBig


@override_settings(MAX_IMAGE_UPLOAD_BYTES=3)
def test_upload_limit_and_both_serializer_entry_points():
    validate_image_size(SimpleUploadedFile('a.png', b'123'))
    with pytest.raises(serializers.ValidationError):
        validate_image_size(SimpleUploadedFile('a.png', b'1234'))
    assert validate_image_size in ImageUploadSerializer().fields['file'].validators
    assert validate_image_size in CreatePostSerializer().fields['media'].validators


@override_settings(MAX_IMAGE_UPLOAD_BYTES=3)
def test_streaming_upload_limit_counts_chunks_before_storage():
    handler = LimitedUploadHandler()
    assert handler.receive_data_chunk(b'12', 0) == b'12'
    assert handler.receive_data_chunk(b'3', 2) == b'3'
    with pytest.raises(RequestDataTooBig):
        handler.receive_data_chunk(b'4', 3)
    assert handler.file_complete(3) is None


def test_new_post_paths_do_not_reveal_email_or_original_filename():
    author_id = uuid.uuid4()
    post = SimpleNamespace(authorId_id=author_id, authorId='private@example.com', pk=uuid.uuid4())
    path = post_media_upload_to(post, 'private-photo.PNG')
    assert path.startswith(f'posts/{author_id}/{post.pk}/')
    assert path.endswith('.png')
    assert 'private' not in path
    assert path != post_media_upload_to(post, 'private-photo.PNG')


@override_settings(S3_PUBLIC_BASE_URL='https://project.supabase.co/storage/v1/object/public/media')
def test_supabase_public_url_is_not_s3_endpoint_and_escapes_names():
    storage = PublicS3Storage(access_key='test', secret_key='test', bucket_name='media',
                             endpoint_url='https://project.storage.supabase.co/storage/v1/s3',
                             region_name='test-region', addressing_style='path')
    assert storage.url('posts/a b.png') == 'https://project.supabase.co/storage/v1/object/public/media/posts/a%20b.png'
    assert storage.connection.meta.client.meta.endpoint_url.endswith('/storage/v1/s3')
    assert storage.connection.meta.client.meta.config.s3['addressing_style'] == 'path'


def test_environment_configuration_without_reading_real_dotenv():
    # Run settings as a separate module so pytest's settings are not changed.
    spec = importlib.util.spec_from_file_location('isolated_settings', 'config/settings.py')
    module = importlib.util.module_from_spec(spec)
    with patch.dict('os.environ', {'DJANGO_READ_DOTENV': 'false', 'DJANGO_DEBUG': 'false',
                                  'DJANGO_ALLOWED_HOSTS': 'api.example.com',
                                  'DJANGO_CORS_ALLOWED_ORIGINS': 'https://app.example.com',
                                  'DJANGO_TRUST_PROXY': 'true'}, clear=True):
        spec.loader.exec_module(module)
    assert module.DEBUG is False
    assert module.ALLOWED_HOSTS == ['api.example.com']
    assert module.CORS_ALLOWED_ORIGINS == ['https://app.example.com']
    assert module.SECURE_PROXY_SSL_HEADER == ('HTTP_X_FORWARDED_PROTO', 'https')
    assert len(module.MIDDLEWARE) == len(set(module.MIDDLEWARE))
    assert module.STORAGES['default']['BACKEND'].endswith('FileSystemStorage')
    assert module.REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] == {'login': '5/min', 'register': '3/hour'}


def test_supabase_settings_require_complete_https_configuration():
    from django.core.exceptions import ImproperlyConfigured

    def load():
        spec = importlib.util.spec_from_file_location('isolated_settings', 'config/settings.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    env = {'DJANGO_READ_DOTENV': 'false', 'USE_S3_STORAGE': 'true'}
    with patch.dict('os.environ', env, clear=True), pytest.raises(ImproperlyConfigured):
        load()
    env.update(S3_ACCESS_KEY_ID='test', S3_SECRET_ACCESS_KEY='test', S3_BUCKET_NAME='media',
               S3_REGION_NAME='test-region', S3_ENDPOINT_URL='https://project.storage.supabase.co/storage/v1/s3',
               S3_PUBLIC_BASE_URL='https://project.supabase.co/storage/v1/object/public/media',
               DJANGO_SECURE_SSL_REDIRECT='true', DB_SSLMODE='require')
    with patch.dict('os.environ', env, clear=True):
        settings = load()
    assert settings.STORAGES['default']['OPTIONS']['default_acl'] is None
    assert settings.STORAGES['default']['OPTIONS']['addressing_style'] == 'path'
    assert settings.SESSION_COOKIE_SECURE and settings.CSRF_COOKIE_SECURE
    assert settings.DATABASES['default']['OPTIONS']['sslmode'] == 'require'
    env['S3_ENDPOINT_URL'] = 'http://insecure.example'
    with patch.dict('os.environ', env, clear=True), pytest.raises(ImproperlyConfigured):
        load()
