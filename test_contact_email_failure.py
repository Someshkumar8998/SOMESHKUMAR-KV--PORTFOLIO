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
            "Resend email API returned HTTP 403: invalid key re_test_key"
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

        with patch.object(app.config, "RESEND_API_KEY", "re_test_key"), \
                self.assertLogs("portfolio", level="ERROR") as logs:
            response = app.view_contact(request, app.Response())

        page = response.body.decode("utf-8")
        self.assertEqual(response.status, "502 Bad Gateway")
        safe_detail = "Resend email API returned HTTP 403: invalid key [REDACTED]"
        self.assertIn(safe_detail, page)
        self.assertNotIn("re_test_key", page)
        self.assertIn(
            'data-email-error="Resend email API returned HTTP 403: invalid key [REDACTED]"',
            page,
        )
        self.assertIn(safe_detail, logs.output[0])
        self.assertNotIn("re_test_key", logs.output[0])
        save.assert_called_once()
        send_email.assert_called_once()


if __name__ == "__main__":
    unittest.main()
