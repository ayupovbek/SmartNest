import tempfile
import unittest

from pathlib import Path
from app import create_app


class WebTests(unittest.TestCase):

    def test_restart(self):

        with tempfile.TemporaryDirectory() as folder:

            path = Path(folder) / "test.db"

            login = {
                "user": "demo",
                "password": "smartnest"
            }

            client = create_app(path).test_client()

            # Unauthorized access

            self.assertEqual(
                client.post("/power/0/0").status_code,
                401
            )

            # Login

            client.post(
                "/login",
                data=login
            )

            # Initial device states

            self.assertEqual(
                client.get("/").data.count(b">ON<"),
                2
            )

            # Turn off all devices

            client.post("/power/0/0")

            # Turn on the second device

            client.post("/power/2/1")

            # Simulate application restart

            client = create_app(path).test_client()

            client.post(
                "/login",
                data=login
            )

            page = client.get("/").data

            # Verify database persistence

            self.assertEqual(
                page.count(b">ON<"),
                1
            )

            self.assertIn(
                b'action="/power/2/0"',
                page
            )

            self.assertIn(
                b"Ceiling light - ON",
                page
            )