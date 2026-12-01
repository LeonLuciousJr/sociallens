from django.conf import settings
from rest_framework import serializers


def validate_image_size(image):
    if image.size > settings.MAX_IMAGE_UPLOAD_BYTES:
        raise serializers.ValidationError("Image exceeds the upload size limit.")
