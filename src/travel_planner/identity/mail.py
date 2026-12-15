"""Verification only. Never return a challenge through the web API."""
from email.message import EmailMessage
import os
import smtplib
import ssl


def configured():
    return all(os.getenv(key, "").strip() for key in ("TRAVEL_GMAIL_SENDER", "TRAVEL_GMAIL_APP_PASSWORD"))


def deliver(email, code):
    sender = os.environ["TRAVEL_GMAIL_SENDER"]
    message = EmailMessage()
    message["From"], message["To"] = sender, email
    message["Subject"] = "Verify your Trotters email"
    message.set_content(f"Your code is {code}. It expires in 10 minutes. If you didn't request it, ignore this email.")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=12, context=ssl.create_default_context()) as smtp:
        smtp.login(sender, os.environ["TRAVEL_GMAIL_APP_PASSWORD"])
        smtp.send_message(message)
