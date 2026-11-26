import re
import random
from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


DEFAULT_HOME_STEPS = [
    {
        "icon": "fa-solid fa-cloud-arrow-up",
        "title": "1. Sube tu Video",
        "desc": "Arrastra tu archivo MP4, MOV o WebM en formato vertical (9:16) u horizontal (16:9) y previsualízalo al instante."
    },
    {
        "icon": "fa-solid fa-wand-magic-sparkles",
        "title": "2. Elige o Crea tu Estilo",
        "desc": "Selecciona entre decenas de plantillas virales con caja deslizante, neón o palabra única, o diseña el tuyo en Plan PRO."
    },
    {
        "icon": "fa-solid fa-microchip",
        "title": "3. IA Sincroniza Palabra por Palabra",
        "desc": "Nuestro motor de inteligencia artificial transcribe el audio en español con precisión milimétrica y animaciones fluidas."
    },
    {
        "icon": "fa-solid fa-download",
        "title": "4. Descarga y Publica",
        "desc": "Obtén tu video en alta definición listo para disparar la retención en TikTok, Instagram Reels y YouTube Shorts."
    },
]

SITE_THEMES = {
    "studio_dark": {
        "id": "studio_dark",
        "name": "Obsidian & Gold (Oscuro Estudio)",
        "desc": "Fondo carbón profundo con acento amarillo solar y alto contraste.",
        "is_light": False,
        "bg_main": "#0d0d12",
        "bg_nav": "rgba(18, 18, 26, 0.94)",
        "bg_card": "#15151f",
        "bg_subtle": "#111118",
        "border": "#252534",
        "text_main": "#e6e6e6",
        "text_muted": "#9ca3af",
        "heading": "#ffffff",
        "accent": "#FFD400",
        "accent_hover": "#ffe033",
        "accent_fg": "#000000",
    },
    "editorial_light": {
        "id": "editorial_light",
        "name": "Swiss Studio (Claro Editorial)",
        "desc": "Estética limpia tipo SaaS profesional sobre blanco hueso, tinta oscura y azul cobalto.",
        "is_light": True,
        "bg_main": "#f5f5f2",
        "bg_nav": "rgba(255, 255, 255, 0.94)",
        "bg_card": "#ffffff",
        "bg_subtle": "#ecece6",
        "border": "#dcdcd4",
        "text_main": "#18181b",
        "text_muted": "#52525b",
        "heading": "#09090b",
        "accent": "#2563eb",
        "accent_hover": "#1d4ed8",
        "accent_fg": "#ffffff",
    },
    "cinema_slate": {
        "id": "cinema_slate",
        "name": "Cinema Slate (Pizarra Audiovisual)",
        "desc": "Gris pizarra mate estilo sala de montaje cinematográfico con acento coral vibrante.",
        "is_light": False,
        "bg_main": "#15171c",
        "bg_nav": "rgba(25, 28, 35, 0.95)",
        "bg_card": "#1e2129",
        "bg_subtle": "#121418",
        "border": "#2f3441",
        "text_main": "#e4e7ec",
        "text_muted": "#98a2b3",
        "heading": "#ffffff",
        "accent": "#ff5a36",
        "accent_hover": "#ff7252",
        "accent_fg": "#ffffff",
    },
}


class AppSetting(db.Model):
    __tablename__ = "app_settings"

    id = db.Column(db.Integer, primary_key=True)
    guest_max_videos = db.Column(db.Integer, default=1, nullable=False)
    guest_max_seconds = db.Column(db.Integer, default=30, nullable=False)
    seconds_per_ad = db.Column(db.Integer, default=15, nullable=False)
    max_video_seconds = db.Column(db.Integer, default=180, nullable=False)
    daily_user_limit = db.Column(db.Integer, default=10, nullable=False)
    max_file_mb = db.Column(db.Integer, default=150, nullable=False)
    pro_style_extra_ads = db.Column(db.Integer, default=1, nullable=False)
    google_login_bonus_credits = db.Column(db.Integer, default=2, nullable=False)
    pro_max_video_seconds = db.Column(db.Integer, default=600, nullable=False)
    pro_max_file_mb = db.Column(db.Integer, default=500, nullable=False)
    pro_monthly_price = db.Column(db.Numeric(10, 2), default=9.99, nullable=False)
    ad_provider = db.Column(db.String(30), default="youtube", nullable=False)
    ad_duration_seconds = db.Column(db.Integer, default=15, nullable=False)
    ad_youtube_url = db.Column(db.Text, default="https://www.youtube.com/watch?v=dQw4w9WgXcQ", nullable=False)
    adsense_client_id = db.Column(db.String(60), default="", nullable=False)
    adsense_auto_ads = db.Column(db.Boolean, default=True, nullable=False)
    adsense_slot_id = db.Column(db.String(80), default="", nullable=False)
    adsense_slot_top = db.Column(db.String(60), default="", nullable=False)
    adsense_slot_bottom = db.Column(db.String(60), default="", nullable=False)
    ads_txt_extra = db.Column(db.Text, nullable=True)

    # ── Identidad Visual, Temas y Módulo SEO (Admin) ──
    site_theme = db.Column(db.String(40), default="studio_dark", nullable=False)
    site_name_custom = db.Column(db.String(120), default="Karaoke Box Pro", nullable=False)
    logo_url = db.Column(db.String(255), default="", nullable=False)
    favicon_url = db.Column(db.String(255), default="", nullable=False)
    og_image_url = db.Column(db.String(255), default="", nullable=False)
    seo_title = db.Column(db.String(255), default="Karaoke Box Pro · Generador de Subtítulos Animados con IA", nullable=False)
    seo_description = db.Column(
        db.Text,
        default="Genera subtítulos animados estilo karaoke, Hormozi, TikTok y Reels automáticamente con IA palabra por palabra en segundos.",
        nullable=False,
    )
    seo_keywords = db.Column(
        db.String(255),
        default="subtitulos karaoke, subtitulos automaticos ia, subtitulos tiktok, subtitulos reels, estilo hormozi",
        nullable=False,
    )
    seo_robots = db.Column(db.String(60), default="index, follow", nullable=False)
    seo_canonical_url = db.Column(db.String(255), default="", nullable=False)
    google_site_verification = db.Column(db.String(150), default="", nullable=False)
    seo_head_extra = db.Column(db.Text, nullable=True)

    # ── Contacto y Configuración Visual del Home (Admin) ──
    contact_email = db.Column(db.String(191), default="soporte@tudominio.com", nullable=False)
    home_hero_badge = db.Column(db.String(120), default="IA DE TRANSCRIPCIÓN & SUBTÍTULOS VIRALES", nullable=False)
    home_hero_title = db.Column(db.String(255), default="Subtítulos Animados Tipo Karaoke en Segundos", nullable=False)
    home_hero_subtitle = db.Column(
        db.Text,
        default="Convierte tus videos en contenido viral para TikTok, Reels y Shorts con IA de precisión, estilos dinámicos personalizables y renderizado ultrarrápido.",
        nullable=False,
    )
    home_slider_videos = db.Column(db.Text, default="https://www.youtube.com/watch?v=dQw4w9WgXcQ", nullable=False)
    home_steps_json = db.Column(db.JSON, nullable=True)
    home_showcase_videos = db.Column(db.Text, default="https://www.youtube.com/watch?v=dQw4w9WgXcQ", nullable=False)

    # ── Integración Google OAuth & Verificación por Correo (Admin) ──
    google_client_id = db.Column(db.String(255), default="", nullable=False)
    google_client_secret = db.Column(db.String(255), default="", nullable=False)
    require_email_verification = db.Column(db.Boolean, default=True, nullable=False)
    smtp_host = db.Column(db.String(150), default="smtp.gmail.com", nullable=False)
    smtp_port = db.Column(db.Integer, default=587, nullable=False)
    smtp_user = db.Column(db.String(191), default="", nullable=False)
    smtp_password = db.Column(db.String(255), default="", nullable=False)
    smtp_from_name = db.Column(db.String(120), default="Karaoke Studio", nullable=False)

    max_concurrent_jobs = db.Column(db.Integer, default=2, nullable=False)
    watermark_guest = db.Column(db.Boolean, default=True)
    watermark_logged_in = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def theme_vars(self) -> dict:
        return SITE_THEMES.get(self.site_theme, SITE_THEMES["studio_dark"])

    @staticmethod
    def _extract_yt_id(url: str) -> str:
        url = (url or "").strip()
        if not url:
            return ""
        patterns = [
            r"(?:v=|\/embed\/|\/shorts\/|youtu\.be\/)([A-Za-z0-9_-]{11})",
            r"^([A-Za-z0-9_-]{11})$",
        ]
        for pat in patterns:
            m = re.search(pat, url)
            if m:
                return m.group(1)
        return ""

    @classmethod
    def _parse_media_sources(cls, raw_text: str) -> list[dict]:
        items = []
        for idx, line in enumerate((raw_text or "").splitlines(), start=1):
            clean = line.strip()
            if not clean:
                continue
            if "|" in clean:
                title_part, url_part = clean.split("|", 1)
                title = title_part.strip() or f"Ejemplo #{idx}"
                url = url_part.strip()
            else:
                title = f"Demo #{idx}"
                url = clean

            if not url:
                continue

            yt_id = cls._extract_yt_id(url)
            if yt_id:
                items.append({
                    "type": "youtube",
                    "yt_id": yt_id,
                    "url": url,
                    "title": title,
                    "embed_url": f"https://www.youtube.com/embed/{yt_id}?rel=0&modestbranding=1",
                })
            else:
                items.append({
                    "type": "video",
                    "yt_id": "",
                    "url": url,
                    "title": title,
                    "embed_url": url,
                })
        return items

    @property
    def youtube_urls_list(self) -> list[str]:
        raw = (self.ad_youtube_url or "").splitlines()
        return [u.strip() for u in raw if u.strip()]

    @property
    def youtube_video_ids(self) -> list[str]:
        ids = []
        for u in self.youtube_urls_list:
            vid = self._extract_yt_id(u)
            if vid and vid not in ids:
                ids.append(vid)
        return ids

    @property
    def youtube_video_id(self) -> str:
        ids = self.youtube_video_ids
        return random.choice(ids) if ids else ""

    @property
    def slider_media_items(self) -> list[dict]:
        return self._parse_media_sources(self.home_slider_videos)

    @property
    def showcase_media_items(self) -> list[dict]:
        return self._parse_media_sources(self.home_showcase_videos)

    @property
    def home_steps(self) -> list[dict]:
        if isinstance(self.home_steps_json, list) and len(self.home_steps_json) > 0:
            return self.home_steps_json
        return DEFAULT_HOME_STEPS

    @classmethod
    def get_current(cls):
        cfg = cls.query.first()
        if not cfg:
            cfg = cls(
                guest_max_videos=1,
                guest_max_seconds=30,
                seconds_per_ad=15,
                max_video_seconds=180,
                daily_user_limit=10,
                max_file_mb=150,
                pro_style_extra_ads=1,
                google_login_bonus_credits=2,
                pro_max_video_seconds=600,
                pro_max_file_mb=500,
                pro_monthly_price=9.99,
                ad_provider="youtube",
                ad_duration_seconds=15,
                ad_youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                adsense_client_id="",
                adsense_auto_ads=True,
                adsense_slot_id="",
                adsense_slot_top="",
                adsense_slot_bottom="",
                ads_txt_extra="",
                site_theme="studio_dark",
                site_name_custom="Karaoke Box Pro",
                logo_url="",
                favicon_url="",
                og_image_url="",
                seo_title="Karaoke Box Pro · Generador de Subtítulos Animados con IA",
                seo_description="Genera subtítulos animados estilo karaoke, Hormozi, TikTok y Reels automáticamente con IA palabra por palabra en segundos.",
                seo_keywords="subtitulos karaoke, subtitulos automaticos ia, subtitulos tiktok, subtitulos reels, estilo hormozi",
                seo_robots="index, follow",
                seo_canonical_url="",
                google_site_verification="",
                seo_head_extra="",
                contact_email="soporte@tudominio.com",
                home_hero_badge="IA DE TRANSCRIPCIÓN & SUBTÍTULOS VIRALES",
                home_hero_title="Subtítulos Animados Tipo Karaoke en Segundos",
                home_hero_subtitle="Convierte tus videos en contenido viral para TikTok, Reels y Shorts con IA de precisión, estilos dinámicos personalizables y renderizado ultrarrápido.",
                home_slider_videos="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                home_steps_json=DEFAULT_HOME_STEPS,
                home_showcase_videos="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                google_client_id="",
                google_client_secret="",
                require_email_verification=True,
                smtp_host="smtp.gmail.com",
                smtp_port=587,
                smtp_user="",
                smtp_password="",
                smtp_from_name="Karaoke Studio",
                max_concurrent_jobs=2,
                watermark_guest=True,
                watermark_logged_in=False,
            )
            db.session.add(cfg)
            db.session.commit()
        return cfg


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(191), unique=True, nullable=False)
    name = db.Column(db.String(120), default="")
    password_hash = db.Column(db.String(255), nullable=True)
    google_id = db.Column(db.String(191), unique=True, nullable=True)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    verification_token = db.Column(db.String(120), nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
    is_pro = db.Column(db.Boolean, default=False)
    pro_expires_at = db.Column(db.DateTime, nullable=True)
    ad_credits = db.Column(db.Integer, default=0)
    videos_today = db.Column(db.Integer, default=0)
    total_videos_generated = db.Column(db.Integer, default=0)
    last_reset_date = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def has_active_pro(self) -> bool:
        if self.is_admin:
            return True
        if not self.is_pro:
            return False
        if self.pro_expires_at and self.pro_expires_at < datetime.utcnow():
            self.is_pro = False
            db.session.commit()
            return False
        return True

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def sync_daily_reset(self):
        today = date.today()
        if self.last_reset_date != today:
            self.videos_today = 0
            self.last_reset_date = today
            db.session.commit()


class StylePreset(db.Model):
    __tablename__ = "style_presets"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    label = db.Column(db.String(120), nullable=False)
    cat = db.Column(db.String(50), nullable=False, default="sliding")
    desc = db.Column(db.String(255), default="")
    config = db.Column(db.JSON, nullable=False)
    is_premium = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = dict(self.config or {})
        data["id"] = self.slug
        data["label"] = self.label
        data["cat"] = self.cat
        data["desc"] = self.desc
        data["is_premium"] = self.is_premium
        data["is_user_custom"] = False
        return data


class UserStyle(db.Model):
    __tablename__ = "user_styles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    label = db.Column(db.String(120), nullable=False)
    cat = db.Column(db.String(50), nullable=False, default="my_pro")
    desc = db.Column(db.String(255), default="Mi estilo personalizado PRO")
    config = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = dict(self.config or {})
        data["id"] = f"user_{self.id}"
        data["db_id"] = self.id
        data["label"] = self.label
        data["cat"] = "my_pro"
        data["desc"] = self.desc or "Estilo personalizado PRO"
        data["is_premium"] = False
        data["is_user_custom"] = True
        return data


class PromoCode(db.Model):
    __tablename__ = "promo_codes"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    reward_type = db.Column(db.String(30), default="ad_credits", nullable=False)
    reward_value = db.Column(db.Float, default=5.0)
    max_uses = db.Column(db.Integer, default=100)
    used_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)