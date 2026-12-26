import base64
import binascii
import io
import uuid

from django.conf import settings
from django.core import signing
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.urls import reverse
from graphql import GraphQLError
from PIL import Image

from .models import UserImage

# Pillow format: file extension
EXTENSIONS = {"JPEG": "jpg", "PNG": "png", "GIF": "gif", "WEBP": "webp"}
LINK_SALT = "image-link"


def read_image(encoded):
    """Decodes a base64 image and returns its bytes and file extension."""
    max_mb = settings.MAX_IMAGE_BYTES // (1024 * 1024)
    if len(encoded) > settings.MAX_IMAGE_BYTES * 4 / 3 + 4:
        raise GraphQLError(f"The image must be smaller than {max_mb} MB.")
    try:
        data = base64.b64decode(encoded, validate=True)
        with Image.open(io.BytesIO(data), formats=list(EXTENSIONS)) as image:
            image.verify()
            return data, EXTENSIONS[image.format]
    except (binascii.Error, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise GraphQLError("Please choose a JPEG, PNG, GIF or WebP image.")


def save_image(user, encoded):
    if UserImage.objects.filter(user=user).count() >= settings.MAX_IMAGES_PER_USER:
        raise GraphQLError(
            f"This demo keeps up to {settings.MAX_IMAGES_PER_USER} images for each user."
        )
    data, extension = read_image(encoded)
    name = default_storage.save(
        f"user_images/{user.pk}/{uuid.uuid4()}.{extension}", ContentFile(data)
    )
    return UserImage.objects.create(user=user, image_url=name)


def image_link(user_image):
    """A link that opens the image without signing in, until it expires."""
    return reverse("image", args=[signing.dumps(user_image.pk, salt=LINK_SALT)])


def image_from_link(token):
    pk = signing.loads(token, salt=LINK_SALT, max_age=settings.IMAGE_LINK_SECONDS)
    return UserImage.objects.get(pk=pk)
