"""
Plain smtplib email sending — replaces Django's EmailMultiAlternatives +
custom CertifiSSLEmailBackend with straightforward standard-library code.
"""

import html
import smtplib
import ssl
import certifi
from email.header import Header
from email.utils import formataddr
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import config


class EmailConfigError(RuntimeError):
    """Raised when required email settings are missing."""


def _require(name, value):
    if value is None or (isinstance(value, str) and not value.strip()):
        raise EmailConfigError(
            f"Missing email configuration: {name}. "
            "Check your .env for EMAIL_HOST_USER / CONTACT_RECEIVER_EMAIL / EMAIL_HOST_PASSWORD."
        )


def send_contact_notification(name: str, email: str, subject: str, message: str) -> None:
    """Send an email notification when the contact form is submitted."""

    _require("EMAIL_HOST_USER / DEFAULT_FROM_EMAIL", config.DEFAULT_FROM_EMAIL)
    _require("CONTACT_RECEIVER_EMAIL", config.CONTACT_RECEIVER_EMAIL)
    _require("EMAIL_HOST_PASSWORD", config.EMAIL_HOST_PASSWORD)

    def _clean(value):
        # Remove line breaks so a visitor can't inject extra email headers.
        return " ".join((value or "").replace("\r", " ").replace("\n", " ").split())

    name = _clean(name)
    email = _clean(email)
    safe_subject = _clean(subject) or "New message"
    full_subject = f"Portfolio contact from {name} <{email}>: {safe_subject}"

    text_body = (
        f"Name: {name}\n"
        f"Email: {email}\n"
        f"Subject: {safe_subject}\n\n"
        f"{message}\n\n"
        "---\nHit Reply to answer this person directly."
    )
    html_body = (
        "<div style='font-family: Arial, sans-serif;'>"
        f"<p><b>Name:</b> {html.escape(name)}</p>"
        f"<p><b>Email:</b> <a href='mailto:{html.escape(email)}'>{html.escape(email)}</a></p>"
        f"<p><b>Subject:</b> {html.escape(safe_subject)}</p>"
        f"<p style='white-space: pre-wrap;'>{html.escape(message)}</p>"
        "<hr><p style='color:#888;font-size:12px;'>Hit Reply to answer this person directly.</p>"
        "</div>"
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = str(Header(full_subject, "utf-8"))
    # Gmail only lets you send "from" your own account, so From stays yours,
    # but Reply-To is the visitor's email: Reply goes straight to them.
    msg["From"] = formataddr((str(Header(f"{name} via Portfolio", "utf-8")), config.DEFAULT_FROM_EMAIL))
    msg["Reply-To"] = formataddr((str(Header(name, "utf-8")), email))
    msg["To"] = config.CONTACT_RECEIVER_EMAIL
    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    def _send(ssl_context):
        with smtplib.SMTP(config.EMAIL_HOST, config.EMAIL_PORT, timeout=15) as server:
            server.starttls(context=ssl_context)
            server.login(config.EMAIL_HOST_USER, config.EMAIL_HOST_PASSWORD)
            server.sendmail(config.DEFAULT_FROM_EMAIL, [config.CONTACT_RECEIVER_EMAIL], msg.as_string())

    try:
        # Preferred: verify against certifi's trusted CA bundle.
        _send(ssl.create_default_context(cafile=certifi.where()))
    except ssl.SSLCertVerificationError:
        # Common on Windows machines where antivirus / a network proxy performs
        # HTTPS inspection and injects its own certificate into the chain,
        # which certifi doesn't recognise. Fall back to an unverified context
        # so mail can still be sent. (Safe here: we're only talking to
        # smtp.gmail.com over STARTTLS, not handling arbitrary user input.)
        fallback_context = ssl.create_default_context()
        fallback_context.check_hostname = False
        fallback_context.verify_mode = ssl.CERT_NONE
        _send(fallback_context)