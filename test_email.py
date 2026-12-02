"""
Standalone email test — run this directly to check your .env email settings
without going through the browser at all.

Usage:
    python test_email.py
"""

import config
import mailer

print("Checking configuration loaded from .env ...")
print(f"  CONTACT_RECEIVER_EMAIL = {config.CONTACT_RECEIVER_EMAIL!r}")
print(f"  EMAIL_HOST             = {config.EMAIL_HOST}")
print(f"  EMAIL_PORT             = {config.EMAIL_PORT}")
print(f"  EMAIL_HOST_USER        = {'(set)' if config.EMAIL_HOST_USER else '(NOT SET)'}")
print(f"  EMAIL_HOST_PASSWORD    = {'(set)' if config.EMAIL_HOST_PASSWORD else '(NOT SET)'}")
print()

if not config.CONTACT_RECEIVER_EMAIL:
    print("PROBLEM: CONTACT_RECEIVER_EMAIL is missing.")
    print("Fix: set it to the address that should receive messages.")
    raise SystemExit(1)

if not config.EMAIL_HOST_USER or not config.EMAIL_HOST_PASSWORD:
    print("PROBLEM: Gmail SMTP settings are missing.")
    print("Fix: set EMAIL_HOST_USER and EMAIL_HOST_PASSWORD to a Gmail address and App Password.")
    raise SystemExit(1)

print("Config looks OK. Attempting to send a real test email now...")
print()

try:
    mailer.send_contact_notification(
        name="Test Script",
        email="test@example.com",
        subject="Test email from test_email.py",
        message="If you're reading this in your inbox, email sending works!",
    )
    print("SUCCESS: email sent. Check your inbox (and spam folder).")
except Exception as e:
    print(f"FAILED: {type(e).__name__}: {e}")
    print()
    print("Common causes:")
    print("  - Using a normal Gmail password instead of a Gmail App Password")
    print("  - Gmail SMTP is unreachable from the deployment host")
    print("  - The .env file was saved as .env.txt")