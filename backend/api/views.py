import mimetypes

from django.core import signing
from django.core.files.storage import default_storage
from django.http import Http404, HttpResponse

from .images import image_from_link
from .models import UserImage


def image_view(request, token):
    try:
        name = image_from_link(token).image_url
    except (signing.BadSignature, UserImage.DoesNotExist):
        raise Http404("This image link is not valid or has expired.")

    with default_storage.open(name) as file:
        response = HttpResponse(file.read(), content_type=mimetypes.guess_type(name)[0])
    response["Cache-Control"] = "private, max-age=3600"
    return response
