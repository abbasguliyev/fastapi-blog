import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from core.celery import celery_app
from core.settings import settings

@celery_app.task(bind=True, max_retires=3, default_retry_delay=5)
def send_welcome_email(self, email: str, first_name: str):
    try:
        msg = MIMEMultipart()
        msg["FROM"] = settings.MAIL_FROM
        msg["To"] = email
        msg["Subject"] = "Xoş gəldiniz"

        body = f"Salam {first_name}, qeydiyyatınız uğurlu oldu!"
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(settings.MAIL_HOST, settings.MAIL_PORT) as server:
            server.starttls()
            server.login(settings.MAIL_FROM, settings.MAIL_PASSWORD)
            server.sendmail(settings.MAIL_FROM, email, msg.as_string())
    except Exception as exc:
        raise self.retry(exc=exc)