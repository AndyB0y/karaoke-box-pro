from extensions import db
from models import AppSetting, User, StylePreset, PromoCode
from config import Config

INITIAL_PRESETS = {
    "slide_box_yellow": {
        "label": "Deslizante Amarillo Solar",
        "cat": "sliding",
        "desc": "Caja amarilla brillante que se desliza suavemente sobre la palabra hablada",
        "is_premium": False,
        "layout": "slide_box", "font_size": 56, "box_color": "#FFD400", "box_alpha": "00",
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#000000", "bg_type": "none",    "bord": 0,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "slide_box_purple": {
        "label": "Deslizante Púrpura Neón",
        "cat": "sliding",
        "desc": "Píldora morada vibrante con desplazamiento fluido y alto contraste",
        "is_premium": False,
        "layout": "slide_box", "font_size": 56, "box_color": "#7C3AED", "box_alpha": "00",
        "base":   {"color": "#E5E7EB", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#000000", "bg_type": "none",    "bord": 0,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "slide_box_cyan": {
        "label": "Deslizante Cian Eléctrico",
        "cat": "sliding",
        "desc": "Caja azul cian con movimiento interpolado continuo entre palabras",
        "is_premium": True,
        "layout": "slide_box", "font_size": 56, "box_color": "#06B6D4", "box_alpha": "00",
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#000000", "bg_type": "none",    "bord": 0,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "slide_box_pink": {
        "label": "Deslizante Rosa TikTok",
        "cat": "sliding",
        "desc": "Caja magenta neón estilo creador vertical con transición rápida",
        "is_premium": True,
        "layout": "slide_box", "font_size": 56, "box_color": "#EC4899", "box_alpha": "00",
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#000000", "bg_type": "none",    "bord": 0,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "slide_box_red": {
        "label": "Deslizante Rojo YouTube",
        "cat": "sliding",
        "desc": "Caja roja intensa estilo Shorts que sigue tu ritmo de voz",
        "is_premium": False,
        "layout": "slide_box", "font_size": 56, "box_color": "#EF4444", "box_alpha": "00",
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#000000", "bg_type": "none",    "bord": 0,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "slide_box_green": {
        "label": "Deslizante Verde Esmeralda",
        "cat": "sliding",
        "desc": "Píldora verde menta de alto impacto para tutoriales y finanzas",
        "is_premium": False,
        "layout": "slide_box", "font_size": 56, "box_color": "#10B981", "box_alpha": "00",
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#000000", "bg_type": "none",    "bord": 0,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "slide_underline_gold": {
        "label": "Subrayado Deslizante Dorado",
        "cat": "sliding",
        "desc": "Barra subrayada dorada que se desliza por debajo de cada palabra",
        "is_premium": True,
        "layout": "slide_underline", "font_size": 58, "box_color": "#FFD400", "box_alpha": "00",
        "base":   {"color": "#D4D4D8", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFD400", "border": "#000000", "bg_type": "outline", "bord": 4,   "shad": 2, "alpha": "00", "anim": "none"},
    },
    "slide_underline_cyan": {
        "label": "Subrayado Deslizante Neón",
        "cat": "sliding",
        "desc": "Subrayado láser azul eléctrico con movimiento fluido continuo",
        "is_premium": True,
        "layout": "slide_underline", "font_size": 58, "box_color": "#00F0FF", "box_alpha": "00",
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#00F0FF", "border": "#000000", "bg_type": "outline", "bord": 4,   "shad": 2, "alpha": "00", "anim": "none"},
    },
    "hormozi_box": {
        "label": "Hormozi Caja Clásica",
        "cat": "boxes",
        "desc": "Caja amarilla instantánea por palabra con texto negro en negrita",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 4, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#FFD400", "bg_type": "box",     "bord": 8, "shad": 0, "alpha": "00", "anim": "none"},
    },
    "red_pill": {
        "label": "Píldora Roja Reels",
        "cat": "boxes",
        "desc": "Caja roja sólida que resalta al instante cada palabra clave",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#E11D48", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "cyan_box": {
        "label": "Caja Cian Tech",
        "cat": "boxes",
        "desc": "Fondo azul cian brillante ideal para videos de tecnología e IA",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#E2E8F0", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#00E5FF", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "purple_punch": {
        "label": "Caja Violeta Viral",
        "cat": "boxes",
        "desc": "Bloque morado intenso que destaca cada golpe de voz",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#7C3AED", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "lime_box": {
        "label": "Caja Verde Lima",
        "cat": "boxes",
        "desc": "Fondo verde lima radioactivo con máxima visibilidad en móviles",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#84CC16", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "orange_box": {
        "label": "Caja Naranja Fuego",
        "cat": "boxes",
        "desc": "Bloque naranja vibrante para contenido deportivo y motivacional",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#000000", "border": "#F97316", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "white_box_dark": {
        "label": "Etiqueta Blanca Editorial",
        "cat": "boxes",
        "desc": "Caja blanca limpia con letra negra estilo documental moderno",
        "is_premium": False,
        "layout": "line", "font_size": 54,
        "base":   {"color": "#E4E4E7", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#09090B", "border": "#FFFFFF", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "dark_glass": {
        "label": "Cristal Oscuro Elegante",
        "cat": "boxes",
        "desc": "Caja oscura semitransparente con texto dorado premium",
        "is_premium": True,
        "layout": "line", "font_size": 54,
        "base":   {"color": "#D4D4D8", "border": "#000000", "bg_type": "shadow", "bord": 0, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFD400", "border": "#09090B", "bg_type": "box",    "bord": 8, "shad": 0, "alpha": "33", "anim": "none"},
    },
    "neon_green": {
        "label": "Neón Verde Matrix",
        "cat": "glow_text",
        "desc": "Resplandor verde fosforescente sin fondo sobre el video",
        "is_premium": False,
        "layout": "line", "font_size": 58,
        "base":   {"color": "#A1A1AA", "border": "#000000", "bg_type": "outline", "bord": 3, "shad": 1, "alpha": "00", "anim": "none"},
        "active": {"color": "#39FF14", "border": "#39FF14", "bg_type": "glow",    "bord": 6, "shad": 0, "alpha": "00", "anim": "pop"},
    },
    "cyber_pink": {
        "label": "Cyberpunk Magenta",
        "cat": "glow_text",
        "desc": "Texto rosa neón con halo luminoso ideal para clips nocturnos",
        "is_premium": True,
        "layout": "line", "font_size": 58,
        "base":   {"color": "#E4E4E7", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FF2A85", "border": "#FF2A85", "bg_type": "glow",    "bord": 6,   "shad": 0, "alpha": "00", "anim": "pop"},
    },
    "electric_blue": {
        "label": "Láser Azul Eléctrico",
        "cat": "glow_text",
        "desc": "Halo azul brillante de ciencia ficción con efecto pop sutil",
        "is_premium": True,
        "layout": "line", "font_size": 58,
        "base":   {"color": "#CBD5E1", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#38BDF8", "border": "#0284C7", "bg_type": "glow",    "bord": 6,   "shad": 0, "alpha": "00", "anim": "pop"},
    },
    "golden_glow": {
        "label": "Aura Dorada Luxury",
        "cat": "glow_text",
        "desc": "Brillo dorado cálido para podcasts, entrevistas y storytelling",
        "is_premium": True,
        "layout": "line", "font_size": 58,
        "base":   {"color": "#F4F4F5", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FACC15", "border": "#CA8A04", "bg_type": "glow",    "bord": 5,   "shad": 0, "alpha": "00", "anim": "none"},
    },
    "karaoke_fill": {
        "label": "Karaoke Progresivo",
        "cat": "glow_text",
        "desc": "Las palabras se van iluminando y quedan pintadas de dorado",
        "is_premium": False,
        "layout": "progressive", "font_size": 56,
        "base":   {"color": "#9CA3AF", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFD400", "border": "#000000", "bg_type": "outline", "bord": 4,   "shad": 2, "alpha": "00", "anim": "none"},
    },
    "karaoke_mint": {
        "label": "Karaoke Progresivo Menta",
        "cat": "glow_text",
        "desc": "Barrido progresivo en verde agua limpio y moderno",
        "is_premium": False,
        "layout": "progressive", "font_size": 56,
        "base":   {"color": "#94A3B8", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#2DD4BF", "border": "#000000", "bg_type": "outline", "bord": 4,   "shad": 2, "alpha": "00", "anim": "none"},
    },
    "netflix_clean": {
        "label": "Cine Minimalista",
        "cat": "glow_text",
        "desc": "Subtítulo cinematográfico limpio con sombra suave y lectura cómoda",
        "is_premium": False,
        "layout": "line", "font_size": 52,
        "base":   {"color": "#D4D4D8", "border": "#000000", "bg_type": "shadow", "bord": 0, "shad": 3, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#000000", "bg_type": "shadow", "bord": 0, "shad": 3, "alpha": "00", "anim": "none"},
    },
    "pop_yellow": {
        "label": "Pop Zoom Amarillo",
        "cat": "dynamic",
        "desc": "La palabra activa crece con rebote elástico y cambia a amarillo",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 4, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFD400", "border": "#000000", "bg_type": "outline", "bord": 5, "shad": 2, "alpha": "00", "anim": "bounce"},
    },
    "pop_cyan": {
        "label": "Pop Zoom Cian",
        "cat": "dynamic",
        "desc": "Rebote dinámico con cambio instantáneo a azul eléctrico",
        "is_premium": False,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 4, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#00F0FF", "border": "#000000", "bg_type": "outline", "bord": 5, "shad": 2, "alpha": "00", "anim": "bounce"},
    },
    "single_impact": {
        "label": "Impacto Gigante (1 Palabra)",
        "cat": "dynamic",
        "desc": "Una sola palabra gigante en el centro con golpe de zoom",
        "is_premium": True,
        "layout": "single", "font_size": 84,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 5, "shad": 3, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFD400", "border": "#000000", "bg_type": "outline", "bord": 6, "shad": 3, "alpha": "00", "anim": "pop"},
    },
    "single_box_red": {
        "label": "Bloque Único Rojo",
        "cat": "dynamic",
        "desc": "Palabra única dentro de un bloque rojo de máxima retención",
        "is_premium": True,
        "layout": "single", "font_size": 78,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 4,  "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#EF4444", "bg_type": "box",     "bord": 12, "shad": 0, "alpha": "00", "anim": "pop"},
    },
    "single_neon_pink": {
        "label": "Palabra Única Neón",
        "cat": "dynamic",
        "desc": "Una palabra a la vez con brillo neón rosa y rebote rápido",
        "is_premium": True,
        "layout": "single", "font_size": 84,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FF2A85", "border": "#FF2A85", "bg_type": "glow",    "bord": 7, "shad": 0, "alpha": "00", "anim": "bounce"},
    },
    "mrbeast_bold": {
        "label": "Estilo Beast Ultra",
        "cat": "viral",
        "desc": "Contorno negro ultra grueso y texto gigante estilo retos virales",
        "is_premium": True,
        "layout": "line", "font_size": 62,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 5.5, "shad": 3, "alpha": "00", "anim": "none"},
        "active": {"color": "#22C55E", "border": "#000000", "bg_type": "outline", "bord": 6.5, "shad": 3, "alpha": "00", "anim": "bounce"},
    },
    "tiktok_contrast": {
        "label": "TikTok Alto Contraste",
        "cat": "viral",
        "desc": "Palabras blancas con borde grueso y golpe amarillo intenso",
        "is_premium": False,
        "layout": "line", "font_size": 58,
        "base":   {"color": "#FFFFFF", "border": "#000000", "bg_type": "outline", "bord": 4.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FDE047", "border": "#000000", "bg_type": "outline", "bord": 5.5, "shad": 2, "alpha": "00", "anim": "pop"},
    },
    "gamer_twitch": {
        "label": "Streamer Twitch Morado",
        "cat": "viral",
        "desc": "Caja morada Twitch con resplandor y salto en cada palabra",
        "is_premium": True,
        "layout": "line", "font_size": 56,
        "base":   {"color": "#F3E8FF", "border": "#000000", "bg_type": "outline", "bord": 4, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FFFFFF", "border": "#9333EA", "bg_type": "box",     "bord": 8, "shad": 0, "alpha": "00", "anim": "pop"},
    },
    "podcast_clip": {
        "label": "Podcast Clip Viral",
        "cat": "viral",
        "desc": "Caja negra semitransparente con resaltado naranja cálido",
        "is_premium": False,
        "layout": "line", "font_size": 54,
        "base":   {"color": "#E5E7EB", "border": "#000000", "bg_type": "outline", "bord": 3.5, "shad": 2, "alpha": "00", "anim": "none"},
        "active": {"color": "#FB923C", "border": "#18181B", "bg_type": "box",     "bord": 8,   "shad": 0, "alpha": "22", "anim": "none"},
    },
}


def seed_database():
    db.create_all()

    # 1. Reglas globales por defecto (1 video de 20s invitados | 1 anuncio cada 15s registrados)
    AppSetting.get_current()

    # 2. Administrador inicial
    admin_email = Config.ADMIN_EMAIL.strip().lower()
    if not User.query.filter_by(email=admin_email).first():
        admin = User(
            email=admin_email,
            name="Administrador",
            is_admin=True,
            ad_credits=999,
        )
        admin.set_password(Config.ADMIN_PASSWORD)
        db.session.add(admin)

    # 3. Catálogo inicial de estilos
    for slug, cfg in INITIAL_PRESETS.items():
        if not StylePreset.query.filter_by(slug=slug).first():
            st = StylePreset(
                slug=slug,
                label=cfg["label"],
                cat=cfg["cat"],
                desc=cfg["desc"],
                is_premium=cfg.get("is_premium", False),
                is_active=True,
                config={k: v for k, v in cfg.items() if k not in ("label", "cat", "desc", "is_premium")},
            )
            db.session.add(st)

    # 4. Código promocional de bienvenida (+10 anuncios)
    if not PromoCode.query.filter_by(code="BIENVENIDO").first():
        db.session.add(PromoCode(
            code="BIENVENIDO",
            reward_type="ad_credits",
            reward_value=10,
            max_uses=500,
            is_active=True,
        ))

    db.session.commit()