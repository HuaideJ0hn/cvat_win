"""Offline requests with a mock Windows shell. No login, folders created or services required."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import django
from django.conf import settings

ROOT = Path(__file__).resolve().parents[1]
if not settings.configured:
    settings.configure(ALLOWED_HOSTS=["localhost"],
                       BASE_DIR=ROOT / "state", SHARE_ROOT=ROOT / "images",
                       USE_I18N=False, INSTALLED_APPS=[])
    django.setup()
from django.test import RequestFactory
sys.path.insert(0, str(ROOT / "components/windows"))
import local_folders as api


@unittest.skipUnless(sys.platform == "win32", "Windows only")
class FolderTests(unittest.TestCase):
    def setUp(self):
        self.client = RequestFactory(HTTP_HOST="localhost:3000", HTTP_X_CVAT_FOLDERS="1")
        self.user = SimpleNamespace(is_authenticated=True, is_active=True)

    def request(self, method, key=None, **extra):
        req = self.client.generic(method, "/", **extra)
        req.user = self.user
        return api.folders(req, key)

    @patch.object(api.os, "startfile")
    def test_protection(self, launch):
        self.assertEqual(self.request("GET", "app").status_code, 400)
        self.assertEqual(self.request("POST", "app").status_code, 403)
        self.assertEqual(self.request("GET", HTTP_ORIGIN="https://example.invalid").status_code, 403)
        self.assertEqual(self.request("GET", HTTP_SEC_FETCH_SITE="cross-site").status_code, 403)
        self.user.is_authenticated = False
        self.assertEqual(self.request("GET").status_code, 403)
        launch.assert_not_called()

    @patch.object(api.os, "startfile")
    def test_shortcuts(self, launch):
        response = self.request("GET")
        self.assertIn("no-store", response["Cache-Control"])
        data = json.loads(response.content)
        self.assertEqual(set(data["folders"]), set(api.KEYS))
        self.assertIsNone(data["folders"]["masks"])
        headers = dict(HTTP_X_CSRFTOKEN=data["csrf"], HTTP_COOKIE="csrftoken=" + response.cookies["csrftoken"].value)
        for key in ["unknown", "masks", "exports", "images"]:
            self.assertGreaterEqual(self.request("POST", key, **headers).status_code, 400)
        self.assertEqual(self.request("POST", "app", data=b"unexpected", **headers).status_code, 400)
        launch.assert_not_called()
        self.assertEqual(self.request("POST", "app", **headers).status_code, 200)
        launch.assert_called_once_with(str(ROOT), "open")


if __name__ == "__main__":
    unittest.main()
