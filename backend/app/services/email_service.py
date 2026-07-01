"""Email delivery for auth flows."""

import logging
import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailService(ABC):
    @abstractmethod
    async def send_verification_email(self, to_email: str, verify_url: str) -> None: ...

    @abstractmethod
    async def send_password_reset_email(self, to_email: str, reset_url: str) -> None: ...


class ConsoleEmailService(EmailService):
    """Development fallback — logs emails instead of sending."""

    async def send_verification_email(self, to_email: str, verify_url: str) -> None:
        logger.info("EMAIL VERIFICATION for %s: %s", to_email, verify_url)

    async def send_password_reset_email(self, to_email: str, reset_url: str) -> None:
        logger.info("PASSWORD RESET for %s: %s", to_email, reset_url)


class SMTPEmailService(EmailService):
    async def _send(self, to_email: str, subject: str, body: str) -> None:
        message = EmailMessage()
        message["From"] = settings.smtp_from_email
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(message)

    async def send_verification_email(self, to_email: str, verify_url: str) -> None:
        await self._send(
            to_email,
            "Verify your IssueFlow account",
            "Click the link to verify your email:\n\n"
            f"{verify_url}\n\n"
            "This link expires in 24 hours.",
        )

    async def send_password_reset_email(self, to_email: str, reset_url: str) -> None:
        await self._send(
            to_email,
            "Reset your IssueFlow password",
            "Click the link to reset your password:\n\n"
            f"{reset_url}\n\n"
            "This link expires in 1 hour.",
        )


def build_email_service() -> EmailService:
    if settings.email_enabled and settings.smtp_host:
        return SMTPEmailService()
    return ConsoleEmailService()
