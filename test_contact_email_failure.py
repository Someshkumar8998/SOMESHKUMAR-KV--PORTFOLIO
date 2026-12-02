import io
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

import app


class ContactEmailFailureTests(unittest.TestCase):
    @patch("app.db.save_contact_message")
    @patch("app.csrf_valid", return_value=True)
    @patch(
        "app.send_contact_notification",
        side_effect=RuntimeError(
            "Resend email API returned HTTP 403: domain not verified"
        ),
    )
    def test_failure_logs_and_returns_provider_error(self, send_email, csrf, save):
        body = urlencode({
            "name": "Visitor",
            "email": "visitor@example.com",
            "subject": "Hello",
            "message": "Please contact me.",
        }).encode("utf-8")
        request = app.Request({
            "REQUEST_METHOD": "POST",
            "PATH_INFO": "/contact/",
            "CONTENT_LENGTH": str(len(body)),
            "wsgi.input": io.BytesIO(body),
        })

        with self.assertLogs("portfolio", level="ERROR") as logs:
            response = app.view_contact(request, app.Response())

        page = response.body.decode("utf-8")
        self.assertEqual(response.status, "502 Bad Gateway")
        self.assertIn("Resend email API returned HTTP 403: domain not verified", page)
        self.assertIn(
            'data-email-error="Resend email API returned HTTP 403: domain not verified"',
            page,
        )
        self.assertIn(
            "Resend email API returned HTTP 403: domain not verified",
            logs.output[0],
        )
        save.assert_called_once()
        send_email.assert_called_once()


if __name__ == "__main__":
    unittest.main()
