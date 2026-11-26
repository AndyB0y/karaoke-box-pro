import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "cambia-esta-clave-secreta-en-produccion")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:@127.0.0.1:3306/karaoke_saas?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500 MB
    BRANDING_UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "branding")
    FONT_FILE = os.path.join(BASE_DIR, "DejaVuSans-Bold.ttf")
    FONT_URL = (
        "https://huggingface.co/wahregesundheit/Massed-Compute/resolve/"
        "main/Ulti_Img_PreProcess_v8/venv/lib/python3.10/site-packages/"
        "matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf"
    )

    # Administrador por defecto
    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@karaokebox.local")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin1234")

    # Google OAuth 2.0
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")

    # Servidor SMTP para Alertas y Contacto
    SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM_NAME = os.environ.get("SMTP_FROM_NAME", "Karaoke Box Pro")

    # Información del Sitio (para páginas legales de AdSense)
    SITE_NAME = os.environ.get("SITE_NAME", "Karaoke Box Pro")
    CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "soporte@karaokebox.local")
    ADSENSE_CLIENT_ID = os.environ.get("ADSENSE_CLIENT_ID", "")