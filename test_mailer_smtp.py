import unittest
from email import message_from_string
from unittest.mock import patch

import mailer


class GmailSMTPMailerTests(unittest.TestCase):
    @patch("mailer._send_smtp")
    @patch("mailer.request.urlopen")
    def test_configured_gmail_smtp_is_used_before_resend(self, urlopen, send_smtp):
        with patch.object(mailer.config, "EMAIL_HOST_USER", "owner@gmail.com"), \
                patch.object(mailer.config, "EMAIL_HOST_PASSWORD", "test-app-password"), \
                patch.object(mailer.config, "DEFAULT_FROM_EMAIL", "owner@gmail.com"), \
                patch.object(
                    mailer.config, "CONTACT_RECEIVER_EMAIL", "owner@gmail.com"
                ), \
                patch.object(mailer.config, "RESEND_API_KEY", "re_test_key"):
            mailer.send_contact_notification(
                name="Visitor",
                email="visitor@example.com",
                subject="Hello",
                message="Please contact me.",
            )

        sent_message = send_smtp.call_args.args[0]
        self.assertEqual(sent_message["To"], "owner@gmail.com")
        self.assertIn("visitor@example.com", sent_message["Reply-To"])
        self.assertIn("visitor@example.com", sent_message["Subject"])
        parsed = message_from_string(sent_message.as_string())
        body = parsed.get_payload()[0].get_payload(decode=True).decode("utf-8")
        self.assertIn("Please contact me.", body)
        urlopen.assert_not_called()
        send_smtp.assert_called_once()

    @patch("mailer.smtplib.SMTP")
    @patch("mailer.ssl.create_default_context")
    def test_smtp_uses_starttls_auth_and_sends_to_configured_inbox(
        self, create_default_context, smtp_class
    ):
        tls_context = object()
        create_default_context.return_value = tls_context
        server = smtp_class.return_value.__enter__.return_value
        message = mailer.MIMEMultipart("alternative")
        message["Subject"] = "Test"

        with patch.object(mailer.config, "EMAIL_HOST", "smtp.gmail.com"), \
                patch.object(mailer.config, "EMAIL_PORT", 587), \
                patch.object(mailer.config, "EMAIL_HOST_USER", "owner@gmail.com"), \
                patch.object(mailer.config, "EMAIL_HOST_PASSWORD", "test-app-password"), \
                patch.object(mailer.config, "DEFAULT_FROM_EMAIL", "owner@gmail.com"), \
                patch.object(
                    mailer.config, "CONTACT_RECEIVER_EMAIL", "owner@gmail.com"
                ):
            mailer._send_smtp(message)

        smtp_class.assert_called_once_with("smtp.gmail.com", 587, timeout=15)
        server.starttls.assert_called_once_with(context=tls_context)
        server.login.assert_called_once_with("owner@gmail.com", "test-app-password")
        server.sendmail.assert_called_once()
        self.assertEqual(server.sendmail.call_args.args[1], ["owner@gmail.com"])


if __name__ == "__main__":
    unittest.main()
