import json
import unittest
from unittest.mock import patch

import mailer


class ResendMailerTests(unittest.TestCase):
    @patch("mailer.request.urlopen")
    def test_contact_notification_uses_resend_and_sets_reply_to(self, urlopen):
        with patch.object(mailer.config, "RESEND_API_KEY", "re_test_key"), \
                patch.object(mailer.config, "EMAIL_HOST_USER", None), \
                patch.object(mailer.config, "EMAIL_HOST_PASSWORD", None), \
                patch.object(
                    mailer.config,
                    "RESEND_FROM_EMAIL",
                    "Portfolio <onboarding@resend.dev>",
                ), \
                patch.object(
                    mailer.config, "CONTACT_RECEIVER_EMAIL", "owner@example.com"
                ):
            mailer.send_contact_notification(
                name="Visitor",
                email="visitor@example.com",
                subject="Hello",
                message="Please contact me.",
            )

        api_request = urlopen.call_args.args[0]
        payload = json.loads(api_request.data.decode("utf-8"))
        self.assertEqual(api_request.full_url, "https://api.resend.com/emails")
        self.assertEqual(api_request.get_header("Authorization"), "Bearer re_test_key")
        self.assertEqual(payload["to"], ["owner@example.com"])
        self.assertEqual(payload["reply_to"], "visitor@example.com")
        self.assertIn("visitor@example.com", payload["subject"])
        self.assertIn("Please contact me.", payload["text"])
        urlopen.assert_called_once()


if __name__ == "__main__":
    unittest.main()
