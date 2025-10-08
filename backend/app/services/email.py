"""
Email service for sending transactional emails
Uses async SMTP with Jinja2 templates
"""

import logging
from pathlib import Path
from typing import Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import aiosmtplib
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import settings


logger = logging.getLogger(__name__)

# Email templates directory
TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "email"

# Jinja2 environment for email templates
jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


class EmailService:
    """Service for sending emails via SMTP"""

    def __init__(self):
        """Initialize email service with SMTP configuration"""
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        self.from_name = settings.SMTP_FROM_NAME
        self.use_tls = settings.SMTP_USE_TLS

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
    ) -> bool:
        """
        Send an email via SMTP

        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML content of the email
            text_content: Plain text content (fallback)

        Returns:
            True if email sent successfully, False otherwise
        """
        if not settings.smtp_configured:
            logger.warning(
                "SMTP not configured, skipping email send to %s", to_email
            )
            return False

        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = f"{self.from_name} <{self.from_email}>"
            message["To"] = to_email
            message["Subject"] = subject

            # Add plain text part
            if text_content:
                text_part = MIMEText(text_content, "plain", "utf-8")
                message.attach(text_part)

            # Add HTML part
            html_part = MIMEText(html_content, "html", "utf-8")
            message.attach(html_part)

            # Send email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=self.use_tls,
            )

            logger.info("Email sent successfully to %s", to_email)
            return True

        except Exception as e:
            logger.error("Failed to send email to %s: %s", to_email, str(e))
            return False

    def render_template(
        self, template_name: str, **context
    ) -> tuple[str, str]:
        """
        Render email template with context

        Args:
            template_name: Template file name (without extension)
            **context: Template context variables

        Returns:
            Tuple of (html_content, text_content)
        """
        try:
            # Render HTML template
            html_template = jinja_env.get_template(f"{template_name}.html")
            html_content = html_template.render(**context)

            # Try to render text template, fallback to basic text
            try:
                text_template = jinja_env.get_template(
                    f"{template_name}.txt"
                )
                text_content = text_template.render(**context)
            except Exception:
                # Generate basic text version from HTML
                text_content = self._html_to_text(html_content)

            return html_content, text_content

        except Exception as e:
            logger.error("Failed to render template %s: %s", template_name, e)
            raise

    def _html_to_text(self, html_content: str) -> str:
        """
        Convert HTML to plain text (basic implementation)

        Args:
            html_content: HTML content

        Returns:
            Plain text content
        """
        # Basic HTML to text conversion
        import re

        text = re.sub(r"<[^>]+>", "", html_content)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    async def send_verification_email(
        self, to_email: str, full_name: str, verification_link: str
    ) -> bool:
        """
        Send email verification email

        Args:
            to_email: User email
            full_name: User full name
            verification_link: Verification link with token

        Returns:
            True if sent successfully
        """
        html_content, text_content = self.render_template(
            "verification",
            full_name=full_name,
            verification_link=verification_link,
            app_name=settings.APP_NAME,
        )

        return await self.send_email(
            to_email=to_email,
            subject=f"Verify your {settings.APP_NAME} account",
            html_content=html_content,
            text_content=text_content,
        )

    async def send_password_reset_email(
        self, to_email: str, full_name: str, reset_link: str
    ) -> bool:
        """
        Send password reset email

        Args:
            to_email: User email
            full_name: User full name
            reset_link: Password reset link with token

        Returns:
            True if sent successfully
        """
        html_content, text_content = self.render_template(
            "password_reset",
            full_name=full_name,
            reset_link=reset_link,
            app_name=settings.APP_NAME,
        )

        return await self.send_email(
            to_email=to_email,
            subject=f"Reset your {settings.APP_NAME} password",
            html_content=html_content,
            text_content=text_content,
        )

    async def send_welcome_email(
        self, to_email: str, full_name: str
    ) -> bool:
        """
        Send welcome email after successful verification

        Args:
            to_email: User email
            full_name: User full name

        Returns:
            True if sent successfully
        """
        html_content, text_content = self.render_template(
            "welcome",
            full_name=full_name,
            app_name=settings.APP_NAME,
            login_url=f"{settings.FRONTEND_URL}/login",
        )

        return await self.send_email(
            to_email=to_email,
            subject=f"Welcome to {settings.APP_NAME}!",
            html_content=html_content,
            text_content=text_content,
        )

    async def send_password_changed_email(
        self, to_email: str, full_name: str
    ) -> bool:
        """
        Send notification email after password change

        Args:
            to_email: User email
            full_name: User full name

        Returns:
            True if sent successfully
        """
        html_content, text_content = self.render_template(
            "password_changed",
            full_name=full_name,
            app_name=settings.APP_NAME,
            support_email=settings.SMTP_FROM_EMAIL,
        )

        return await self.send_email(
            to_email=to_email,
            subject=f"Your {settings.APP_NAME} password was changed",
            html_content=html_content,
            text_content=text_content,
        )


# Global email service instance
email_service = EmailService()


# Helper functions for easy access
async def send_verification_email(
    to_email: str, full_name: str, verification_token: str
) -> bool:
    """Send email verification email"""
    verification_link = (
        f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
    )
    return await email_service.send_verification_email(
        to_email, full_name, verification_link
    )


async def send_password_reset_email(
    to_email: str, full_name: str, reset_token: str
) -> bool:
    """Send password reset email"""
    reset_link = (
        f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
    )
    return await email_service.send_password_reset_email(
        to_email, full_name, reset_link
    )


async def send_welcome_email(to_email: str, full_name: str) -> bool:
    """Send welcome email"""
    return await email_service.send_welcome_email(to_email, full_name)


async def send_password_changed_email(
    to_email: str, full_name: str
) -> bool:
    """Send password changed notification"""
    return await email_service.send_password_changed_email(
        to_email, full_name
    )
