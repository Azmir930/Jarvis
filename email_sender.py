import os
import smtplib
from email.message import EmailMessage


def send_email(to_address: str, subject: str, body: str) -> str:
    """Send a simple email using SMTP credentials from environment variables.

    Required env vars: SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS
    """
    host = os.environ.get('SMTP_HOST')
    port = os.environ.get('SMTP_PORT')
    user = os.environ.get('SMTP_USER')
    password = os.environ.get('SMTP_PASS')
    if not all([host, port, user, password]):
        return 'SMTP credentials are not configured. Set SMTP_HOST, SMTP_PORT, SMTP_USER and SMTP_PASS.'

    try:
        msg = EmailMessage()
        msg['From'] = user
        msg['To'] = to_address
        msg['Subject'] = subject
        msg.set_content(body)

        with smtplib.SMTP(host, int(port), timeout=10) as s:
            s.starttls()
            s.login(user, password)
            s.send_message(msg)
        return f'Email sent to {to_address}.'
    except Exception as exc:
        return f'Failed to send email: {exc}'
