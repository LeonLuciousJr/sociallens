from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APIClient

from app.models import User


def image_file():
    stream = BytesIO()
    Image.new('RGB', (2, 2), 'blue').save(stream, format='PNG')
    return SimpleUploadedFile('private-name.png', stream.getvalue(), content_type='image/png')


@pytest.mark.django_db
def test_local_upload_and_image_post_survive_production_debug_setting(tmp_path):
    user = User.objects.create_user(email='image@example.com', password='test-password-123')
    client = APIClient()
    client.force_authenticate(user)
    with override_settings(DEBUG=False, MEDIA_ROOT=tmp_path):
        uploaded = client.post('/api/media', {'file': image_file()}, format='multipart')
        assert uploaded.status_code == 201
        assert '/uploads/' in uploaded.data['url']
        post = client.post('/api/posts', {'title': 'Image', 'body': '', 'caption': '', 'mediaType': 'IMAGE',
                                        'media': image_file()}, format='multipart')
        assert post.status_code == 201
        assert str(user.pk) in post.data['media_url']
        assert 'image@example.com' not in post.data['media_url']
        assert 'private-name' not in post.data['media_url']
        client.force_authenticate(None)
        feed = client.get('/api/posts')
        assert feed.status_code == 200
        assert feed.data['results'][0]['media_url'] == post.data['media_url']
        assert len(list(tmp_path.rglob('*.png'))) == 2


@pytest.mark.django_db
@pytest.mark.parametrize('route,field,extra', [
    ('/api/media', 'file', {}),
    ('/api/posts', 'media', {'title': 'Too large', 'mediaType': 'IMAGE'}),
])
def test_oversized_uploads_are_rejected_before_persistence(tmp_path, route, field, extra):
    user = User.objects.create_user(email='limit@example.com', password='test-password-123')
    client = APIClient()
    client.force_authenticate(user)
    with override_settings(DEBUG=False, MEDIA_ROOT=tmp_path, MAX_IMAGE_UPLOAD_BYTES=10):
        response = client.post(route, {**extra, field: image_file()}, format='multipart')
    assert response.status_code == 400
    assert not list(tmp_path.rglob('*'))
