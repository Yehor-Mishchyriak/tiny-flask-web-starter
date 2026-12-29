# *----------------------------------------------------*
#                        IMPORTS
# *----------------------------------------------------*

# built-in
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from datetime import datetime
from email.message import EmailMessage
import os
from smtplib import SMTP_SSL
import ssl

# local
from . import APPLICATION_NAME

# *----------------------------------------------------*
#                 CLASSES AND FUNCTIONS
# *----------------------------------------------------*


class ErrorEmailHandler(logging.Handler):
    def __init__(self, sender: str, recipient: str, app_password: str) -> None:
        super().__init__(logging.ERROR)
        self.name = f"{APPLICATION_NAME}-email-alerts"
        self.sender = sender
        self.recipient = recipient
        self.app_password = app_password
        self.tls_context = ssl.create_default_context()

    def emit(self, record: logging.LogRecord) -> None:
        try:
            message = EmailMessage()
            message["From"] = self.sender
            message["To"] = self.recipient
            message["Subject"] = f"{APPLICATION_NAME} {record.levelname} alert"
            timestamp = datetime.fromtimestamp(record.created).astimezone()
            # Send only event metadata because the log body may contain sensitive data.
            message.set_content(
                f"Time: {timestamp.isoformat(timespec='seconds')}\n"
                f"Level: {record.levelname}\n"
                f"Logger: {record.name}\n\n"
                f"See the {APPLICATION_NAME} application log for the error details."
            )
            with SMTP_SSL(
                "smtp.gmail.com", 465, timeout=5, context=self.tls_context
            ) as smtp:
                smtp.login(self.sender, self.app_password)
                smtp.send_message(message)
        except Exception:
            self.handleError(record)


def configure_logging(
    logs_dir: Path | str,
    file_level: int = logging.DEBUG,
    console_level: int = logging.WARNING,
) -> None:
    """
    Configure file and console logging, and Gmail alerts when configured.

    Args:
        logs_dir: Directory where log files will be stored.
        file_level: Logging level for the file handler (default: DEBUG).
        console_level: Logging level for the console handler (default: WARNING).
    """

    if isinstance(logs_dir, str):
        logs_dir = Path(logs_dir)

    root = logging.getLogger()
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    if not root.handlers:
        console_h = logging.StreamHandler()
        console_h.setLevel(console_level)
        console_h.setFormatter(formatter)
        root.addHandler(console_h)

    file_handler_name = f"{APPLICATION_NAME}-file"
    if not any(handler.name == file_handler_name for handler in root.handlers):
        logs_dir.mkdir(parents=True, exist_ok=True)
        file_h = TimedRotatingFileHandler(
            logs_dir / "app.log", when="midnight", backupCount=7, encoding="utf-8"
        )
        file_h.name = file_handler_name
        file_h.setLevel(file_level)
        file_h.setFormatter(formatter)
        root.addHandler(file_h)
        root.setLevel(min(root.level, file_level, console_level))

    if any(
        handler.name == f"{APPLICATION_NAME}-email-alerts" for handler in root.handlers
    ):
        return

    sender = os.getenv(f"{APPLICATION_NAME}_ALERT_FROM", "").strip()
    recipient = os.getenv(f"{APPLICATION_NAME}_ALERT_TO", "").strip()
    app_password = os.getenv(f"{APPLICATION_NAME}_ALERT_APP_PASSWORD", "").replace(
        " ", ""
    )
    if sender and recipient and app_password:
        root.addHandler(ErrorEmailHandler(sender, recipient, app_password))
        root.setLevel(min(root.level, logging.ERROR))
    elif sender or recipient or app_password:
        root.warning(
            f"Email alerts require {APPLICATION_NAME}_ALERT_FROM, {APPLICATION_NAME}_ALERT_TO, "
            f"and {APPLICATION_NAME}_ALERT_APP_PASSWORD."
        )


# *----------------------------------------------------*


if __name__ == "__main__":
    pass
