"""SMTP booking notifications."""

import logging
import os
import smtplib
import ssl
from email.message import EmailMessage


logger = logging.getLogger(__name__)


def send_booking_notification(booking_details: dict) -> bool:
    recipients = [item.strip() for item in os.getenv("NOTIFY_EMAILS", "").split(",") if item.strip()]
    if not recipients:
        return False
    host = os.getenv("SMTP_HOST")
    if not host:
        logger.warning("SMTP_HOST is not configured")
        return False
    try:
        port = int(os.getenv("SMTP_PORT", "587"))
        use_tls = os.getenv("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes", "on"}
        message = EmailMessage()
        message["Subject"] = "New PowerReach AI booking"
        message["From"] = os.getenv("SMTP_FROM_EMAIL") or os.getenv("SMTP_USERNAME") or "powerreach.ai"
        message["To"] = ", ".join(recipients)
        message.set_content(
            "PowerReach AI booking notification\n\n"
            f"Attendee name: {booking_details.get('name', '')}\n"
            f"Attendee email: {booking_details.get('email', '')}\n"
            f"Start time: {booking_details.get('start_time', '')}\n"
            f"Timezone: {booking_details.get('timezone', '')}\n"
            f"Notes: {booking_details.get('notes', '')}\n"
            f"Cal.com UID/reference: {booking_details.get('uid') or booking_details.get('reference') or ''}\n"
        )
        context = ssl.create_default_context()
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=context, timeout=15) as server:
                if os.getenv("SMTP_USERNAME"):
                    server.login(os.environ["SMTP_USERNAME"], os.getenv("SMTP_PASSWORD", ""))
                server.send_message(message)
        else:
            with smtplib.SMTP(host, port, timeout=15) as server:
                if use_tls:
                    server.starttls(context=context)
                if os.getenv("SMTP_USERNAME"):
                    server.login(os.environ["SMTP_USERNAME"], os.getenv("SMTP_PASSWORD", ""))
                server.send_message(message)
        return True
    except Exception:
        logger.exception("Booking notification failed")
        return False
