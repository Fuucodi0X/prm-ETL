from __future__ import annotations

import smtplib
from email.message import EmailMessage

from prm_etl.core.models import AlertConfig


def send_failure_alert(
    alert_config: AlertConfig,
    recipients: list[str],
    subject: str,
    body: str,
) -> None:
    if not recipients:
        return

    msg = EmailMessage()
    msg["From"] = alert_config.sender
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(alert_config.smtp_host, alert_config.smtp_port, timeout=30) as smtp:
        if alert_config.use_tls:
            smtp.starttls()
        if alert_config.username and alert_config.password:
            smtp.login(alert_config.username, alert_config.password)
        smtp.send_message(msg)
