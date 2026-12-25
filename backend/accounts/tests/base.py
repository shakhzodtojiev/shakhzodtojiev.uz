import shutil
import tempfile
from io import BytesIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient

PASSWORD = "tog-shamoli-42"


def picture(width=900, height=600, kind="PNG"):
    out = BytesIO()
    Image.new("RGB", (width, height), "navy").save(out, kind)
    return SimpleUploadedFile(f"rasm.{kind.lower()}", out.getvalue())


class ApiTest(TestCase):
    def setUp(self):
        cache.clear()
        media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media)
        # Slow hashing only drags the tests out, it isn't needed where security isn't being tested.
        fast = ["django.contrib.auth.hashers.MD5PasswordHasher"]
        self.enterContext(override_settings(MEDIA_ROOT=media, PASSWORD_HASHERS=fast))
        # Letters are sent in a separate thread, in tests right away.
        self.enterContext(patch("accounts.mail.Thread", InlineThread))
        self.client = APIClient(headers={"X-Forwarded-For": "203.0.113.1"})

    def call(self, method, path, data=None, key=None, format="json", ip="203.0.113.1"):
        headers = {"X-Forwarded-For": ip}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        return getattr(self.client, method)(f"/api/v1/{path}", data, format=format, headers=headers)

    def signup(self, username="ali", **changes):
        data = {"name": "Ali Valiyev", "username": username, "email": "", "password": PASSWORD, "device": "Chrome"}
        return self.call("post", "signup/", data | changes)

    def member(self, username="ali", **changes):
        """A new account and its session key."""
        key = self.signup(username, **changes).json()["key"]
        return User.objects.get(username=username), key

    def assertRefused(self, response, **errors):
        self.assertEqual((response.status_code, response.json()), (400, {"errors": errors}))


class InlineThread:
    def __init__(self, target, args, daemon):
        self.run = lambda: target(*args)

    def start(self):
        self.run()
