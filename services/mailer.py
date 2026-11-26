import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app
from config import Config
from models import AppSetting


def _get_smtp_config():
    try:
        st = AppSetting.get_current()
        host = (st.smtp_host or Config.SMTP_HOST or "").strip()
        port = int(st.smtp_port or Config.SMTP_PORT or 587)
        user = (st.smtp_user or Config.SMTP_USER or "").strip()
        password = (st.smtp_password or Config.SMTP_PASSWORD or "").strip()
        from_name = (st.smtp_from_name or Config.SITE_NAME or "Karaoke Studio").strip()
        return host, port, user, password, from_name
    except Exception:
        return (
            Config.SMTP_HOST,
            int(Config.SMTP_PORT or 587),
            Config.SMTP_USER,
            Config.SMTP_PASSWORD,
            Config.SITE_NAME,
        )


def send_email_sync(to_email: str, subject: str, html_body: str) -> tuple[bool, str]:
    host, port, user, password, from_name = _get_smtp_config()
    if not host or not user or not password:
        return False, "Faltan credenciales SMTP (Servidor, Correo o Contraseña) en el Panel Admin."

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{from_name} <{user}>"
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        if port == 465:
            server = smtplib.SMTP_SSL(host, port, timeout=15)
        else:
            server = smtplib.SMTP(host, port, timeout=15)
            server.ehlo()
            server.starttls()
        server.login(user, password)
        server.sendmail(user, [to_email], msg.as_string())
        server.quit()
        return True, "Correo enviado correctamente."
    except Exception as e:
        print(f">>> [MAILER ERROR] {e}")
        return False, f"Error SMTP: {e}"


def send_email_async(to_email: str, subject: str, html_body: str):
    app = current_app._get_current_object()

    def _worker():
        with app.app_context():
            send_email_sync(to_email, subject, html_body)

    threading.Thread(target=_worker, daemon=True).start()