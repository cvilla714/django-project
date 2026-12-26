import mimetypes

from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from vercel.blob import sync as blob


class VercelBlobStorage(Storage):
    """Keeps files in a private Vercel Blob store."""

    def _save(self, name, content):
        content_type, _ = mimetypes.guess_type(name)
        content.seek(0)
        blob.put_blob(name, content.read(), access="private", content_type=content_type)
        return name

    def _open(self, name, mode="rb"):
        return ContentFile(blob.get_blob(name, access="private").body, name=name)

    def delete(self, name):
        blob.delete_blob(name)

    def exists(self, name):
        try:
            blob.head_blob(name)
        except blob.BlobNotFoundError:
            return False
        return True
