from datetime import datetime
from pathlib import Path
import smtplib
from email.message import EmailMessage

from backend.config import get_settings


class EmailService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.outbox_dir = Path(__file__).resolve().parents[2] / "backend" / "local_store" / "outbox"
        self.outbox_dir.mkdir(parents=True, exist_ok=True)

    def send_payment_confirmation(self, email: str, payment_id: str) -> None:
        subject = "SlapWin Premium Activated"
        body = (
            "Your payment was successful.\n"
            f"Payment ID: {payment_id}\n"
            "Thank you for upgrading to SlapWin Premium.\n"
        )
        if self.settings.smtp_enabled and not self.settings.enable_mock_email:
            message = EmailMessage()
            message["From"] = self.settings.email_from
            message["To"] = email
            message["Subject"] = subject
            message.set_content(body)
            with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port, timeout=20) as server:
                if self.settings.smtp_use_tls:
                    server.starttls()
                server.login(self.settings.smtp_username, self.settings.smtp_password)
                server.send_message(message)
            return
        content = f"To: {email}\nSubject: {subject}\n\n{body}"
        stamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        (self.outbox_dir / f"{stamp}_{email.replace('@', '_')}.txt").write_text(
            content,
            encoding="utf-8",
        )
