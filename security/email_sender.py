import os
import smtplib

from email.message import EmailMessage


def send_otp_email(receiver, otp):

    sender = os.environ.get("EMAIL_ADDRESS")
    password = os.environ.get("EMAIL_APP_PASSWORD")

    if not sender or not password:

        raise Exception(
            "EMAIL_ADDRESS or EMAIL_APP_PASSWORD is not configured."
        )

    message = EmailMessage()

    message["Subject"] = "RoomFinder Email Verification"
    message["From"] = sender
    message["To"] = receiver

    message.set_content(
        f"""
Hello,

Your RoomFinder verification code is:

{otp}

This code expires in 10 minutes.

If you did not create a RoomFinder account,
you can safely ignore this email.

RoomFinder
"""
    )

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465
    ) as smtp:

        smtp.login(
            sender,
            password
        )

        smtp.send_message(message)