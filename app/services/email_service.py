"""Email sending with Jinja2 templates and SMTP."""

import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import get_settings


def _template_dir() -> Path:
    """Directory containing email templates (app/templates/email)."""
    return Path(__file__).resolve().parent.parent / "templates" / "email"


def _strip_html(html: str) -> str:
    """Rough plain-text version of HTML for multipart emails."""
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"</p>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\n{2,}", "\n\n", text).strip()


class EmailService:
    """Send emails using Jinja2 templates and SMTP."""

    TEMPLATE_WELCOME = "welcome.html"
    TEMPLATE_RESET_PASSWORD = "reset_password.html"

    def __init__(self):
        self.settings = get_settings()
        self._env: Optional[Environment] = None

    @property
    def _jinja_env(self) -> Environment:
        """Lazy Jinja2 environment for email templates."""
        if self._env is None:
            self._env = Environment(
                loader=FileSystemLoader(str(_template_dir())),
                autoescape=select_autoescape(["html", "xml"]),
            )
        return self._env

    def render_template(
        self,
        template_name: str,
        **context: Any,
    ) -> tuple[str, str]:
        """Render a Jinja2 email template. Returns (html_body, text_body)."""
        template = self._jinja_env.get_template(template_name)
        html = template.render(**context)
        text = _strip_html(html)
        return html, text

    def _is_configured(self) -> bool:
        """True if SMTP is configured and emails should be sent."""
        return bool(self.settings.SMTP_HOST and self.settings.EMAIL_FROM)

    def _from_header(self) -> str:
        """Formatted From address, e.g. 'App Name <noreply@example.com>'."""
        addr = self.settings.EMAIL_FROM or ""
        if self.settings.EMAIL_FROM_NAME:
            return f"{self.settings.EMAIL_FROM_NAME} <{addr}>"
        return addr

    def send_email(
        self,
        to: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None,
    ) -> bool:
        """
        Send an email. Uses multipart (plain + HTML).
        If SMTP is not configured, no-op and return True.
        """
        if not self._is_configured():
            return True
        plain = text_body if text_body is not None else _strip_html(html_body)
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self._from_header()
        msg["To"] = to
        msg.attach(MIMEText(plain, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))
        try:
            with smtplib.SMTP(self.settings.SMTP_HOST, self.settings.SMTP_PORT) as smtp:
                if self.settings.SMTP_USE_TLS:
                    smtp.starttls()
                if self.settings.SMTP_USER and self.settings.SMTP_PASSWORD:
                    smtp.login(self.settings.SMTP_USER, self.settings.SMTP_PASSWORD)
                smtp.sendmail(self.settings.EMAIL_FROM, to, msg.as_string())
        except Exception as e:
            print("Error sending email =====> ", e)
            return False
        return True

    def send_welcome(self, to: str, name: str, verification_link: str) -> bool:
        """Send welcome email using templates/email/welcome.html."""
        html, text = self.render_template(
            self.TEMPLATE_WELCOME, name=name, verification_link=verification_link
        )
        return self.send_email(to, "Welcome", html, text)

    def send_reset_password(self, to: str, name: str, reset_link: str) -> bool:
        """Send pas sword reset email using templates/email/reset_password.html."""
        html, text = self.render_template(
            self.TEMPLATE_RESET_PASSWORD,
            name=name,
            reset_link=reset_link,
        )
        return self.send_email(to, "Reset your password", html, text)
