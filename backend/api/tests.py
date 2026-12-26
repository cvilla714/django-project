import base64
import io
import json
import tempfile

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from PIL import Image

from .models import UserImage

PASSWORD = "a-long-test-password"


def png():
    buffer = io.BytesIO()
    Image.new("RGB", (4, 4), "red").save(buffer, "PNG")
    return buffer.getvalue()


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ApiTests(TestCase):
    def query(self, query, token=None, **variables):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        response = self.client.post(
            "/graphql/",
            json.dumps({"query": query, "variables": variables}),
            content_type="application/json",
            headers=headers,
        )
        return response.json()

    def register(self, username="ada", password=PASSWORD):
        return self.query(
            """mutation ($u: String!, $p: String!) {
              register(username: $u, password: $p, email: "ada@example.com") {
                user { username }
              }
            }""",
            u=username,
            p=password,
        )

    def login(self, username="ada", password=PASSWORD):
        return self.query(
            "mutation ($u: String!, $p: String!) { tokenAuth(username: $u, password: $p) { token } }",
            u=username,
            p=password,
        )

    def new_token(self, username="ada"):
        self.register(username)
        return self.login(username)["data"]["tokenAuth"]["token"]

    def upload(self, token, data):
        return self.query(
            "mutation ($i: String!) { uploadImage(image: $i) { success imageUrl } }",
            token,
            i=base64.b64encode(data).decode(),
        )

    def my_images(self, token):
        return self.query("{ myImages { id imageUrl } }", token)

    def test_register_and_login(self):
        self.assertEqual(self.register()["data"]["register"]["user"]["username"], "ada")
        self.assertTrue(self.login()["data"]["tokenAuth"]["token"])
        self.assertIn("errors", self.login(password="wrong"))

    def test_register_rejects_weak_password_and_taken_username(self):
        self.assertIn("too short", self.register(password="abc")["errors"][0]["message"])
        self.register()
        self.assertIn("already exists", self.register()["errors"][0]["message"])
        self.assertEqual(User.objects.count(), 1)

    def test_password_hash_is_not_exposed(self):
        result = self.query("{ __type(name: \"UserType\") { fields { name } } }")
        names = [field["name"] for field in result["data"]["__type"]["fields"]]
        self.assertEqual(names, ["id", "username", "email"])

    def test_upload_and_open_image(self):
        token = self.new_token()
        link = self.upload(token, png())["data"]["uploadImage"]["imageUrl"]
        response = self.client.get(link)
        self.assertEqual(response.content, png())
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertEqual(self.client.get(link + "x").status_code, 404)
        with override_settings(IMAGE_LINK_SECONDS=-1):
            self.assertEqual(self.client.get(link).status_code, 404)

    def test_images_are_private_to_each_user(self):
        ada, bob = self.new_token("ada"), self.new_token("bob")
        self.upload(ada, png())
        self.assertEqual(len(self.my_images(ada)["data"]["myImages"]), 1)
        self.assertEqual(self.my_images(bob)["data"]["myImages"], [])
        self.assertIn("errors", self.my_images(None))

    def test_upload_needs_login_and_a_real_image(self):
        self.assertIn("errors", self.upload(None, png()))
        token = self.new_token()
        for data in (b"<svg onload='alert(1)'/>", b"", b"x" * (3 * 1024 * 1024 + 10)):
            self.assertIn("errors", self.upload(token, data))
        self.assertEqual(UserImage.objects.count(), 0)

    @override_settings(MAX_IMAGES_PER_USER=1)
    def test_upload_limit(self):
        token = self.new_token()
        self.upload(token, png())
        self.assertIn("up to 1 images", self.upload(token, png())["errors"][0]["message"])
