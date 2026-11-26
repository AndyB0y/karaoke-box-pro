import os
import re
import time
from functools import wraps
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import User, StylePreset, AppSetting, PromoCode, SITE_THEMES
from config import Config
from services.mailer import send_email_sync

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

ALLOWED_BRANDING_EXTS = {"png", "jpg", "jpeg", "webp", "svg", "ico"}


def _save_branding_file(file_storage, prefix: str) -> str:
    if not file_storage or not file_storage.filename:
        return ""
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_BRANDING_EXTS:
        return ""
    final_name = f"{prefix}_{int(time.time())}.{ext}"
    dest_folder = current_app.config["BRANDING_UPLOAD_FOLDER"]
    os.makedirs(dest_folder, exist_ok=True)
    file_storage.save(os.path.join(dest_folder, final_name))
    return f"/static/uploads/branding/{final_name}"


def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            flash("Acceso denegado. Se requieren permisos de administrador.", "error")
            return redirect(url_for("public.index"))
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.get("/")
@admin_required
def dashboard():
    setting = AppSetting.get_current()
    styles = StylePreset.query.order_by(StylePreset.id.asc()).all()
    promos = PromoCode.query.order_by(PromoCode.id.desc()).all()
    users = User.query.order_by(User.id.desc()).all()
    env_adsense_client = (Config.ADSENSE_CLIENT_ID or "").strip()

    return render_template(
        "admin/dashboard.html",
        setting=setting,
        styles=styles,
        promos=promos,
        users=users,
        env_adsense_client=env_adsense_client,
        site_themes=SITE_THEMES,
    )


@admin_bp.get("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión de administrador cerrada.", "success")
    return redirect(url_for("public.index"))


# ── TAB: APARIENCIA, IDENTIDAD DE MARCA & MÓDULO SEO ─────────────────
@admin_bp.post("/save-branding-seo")
@admin_required
def save_branding_seo():
    cfg = AppSetting.get_current()

    selected_theme = request.form.get("site_theme", "studio_dark").strip()
    if selected_theme in SITE_THEMES:
        cfg.site_theme = selected_theme

    cfg.site_name_custom = request.form.get("site_name_custom", "").strip() or Config.SITE_NAME

    # Subida o limpieza de Logo Rectangular
    if request.form.get("clear_logo") == "1":
        cfg.logo_url = ""
    else:
        new_logo = _save_branding_file(request.files.get("logo_file"), "logo")
        if new_logo:
            cfg.logo_url = new_logo

    # Subida o limpieza de Ícono / Favicon
    if request.form.get("clear_favicon") == "1":
        cfg.favicon_url = ""
    else:
        new_fav = _save_branding_file(request.files.get("favicon_file"), "favicon")
        if new_fav:
            cfg.favicon_url = new_fav

    # Subida o limpieza de Miniatura Social (OpenGraph 1200x630)
    if request.form.get("clear_og_image") == "1":
        cfg.og_image_url = ""
    else:
        new_og = _save_branding_file(request.files.get("og_image_file"), "og_card")
        if new_og:
            cfg.og_image_url = new_og

    # Módulo SEO Completo
    cfg.seo_title = request.form.get("seo_title", "").strip() or f"{cfg.site_name_custom} · Subtítulos Animados con IA"
    cfg.seo_description = request.form.get("seo_description", "").strip()
    cfg.seo_keywords = request.form.get("seo_keywords", "").strip()
    cfg.seo_robots = request.form.get("seo_robots", "index, follow").strip() or "index, follow"
    cfg.seo_canonical_url = request.form.get("seo_canonical_url", "").strip()
    cfg.google_site_verification = request.form.get("google_site_verification", "").strip()
    cfg.seo_head_extra = request.form.get("seo_head_extra", "").strip()

    db.session.commit()
    flash("Apariencia, identidad visual y configuración SEO guardadas correctamente.", "success")
    return redirect(url_for("admin.dashboard") + "#branding")


# ── TAB: CONFIGURACIÓN DEL HOME & CONTACTO ───────────────────────────
@admin_bp.post("/save-home")
@admin_required
def save_home():
    cfg = AppSetting.get_current()
    cfg.contact_email = request.form.get("contact_email", "").strip() or "soporte@tudominio.com"
    cfg.home_hero_badge = request.form.get("home_hero_badge", "").strip() or "IA DE TRANSCRIPCIÓN & SUBTÍTULOS VIRALES"
    cfg.home_hero_title = request.form.get("home_hero_title", "").strip() or "Subtítulos Animados Tipo Karaoke en Segundos"
    cfg.home_hero_subtitle = request.form.get("home_hero_subtitle", "").strip()

    slider_lines = []
    s_titles = request.form.getlist("slider_titles[]")
    s_urls = request.form.getlist("slider_urls[]")
    for t, u in zip(s_titles, s_urls):
        u_clean = u.strip()
        if u_clean:
            t_clean = t.strip()
            slider_lines.append(f"{t_clean} | {u_clean}" if t_clean else u_clean)
    cfg.home_slider_videos = "\n".join(slider_lines)

    steps = []
    st_icons = request.form.getlist("step_icons[]")
    st_titles = request.form.getlist("step_titles[]")
    st_descs = request.form.getlist("step_descs[]")
    for ic, ti, de in zip(st_icons, st_titles, st_descs):
        if ti.strip() or de.strip():
            steps.append({
                "icon": ic.strip() or "fa-solid fa-star",
                "title": ti.strip(),
                "desc": de.strip(),
            })
    cfg.home_steps_json = steps

    showcase_lines = []
    sh_titles = request.form.getlist("showcase_titles[]")
    sh_urls = request.form.getlist("showcase_urls[]")
    for t, u in zip(sh_titles, sh_urls):
        u_clean = u.strip()
        if u_clean:
            t_clean = t.strip()
            showcase_lines.append(f"{t_clean} | {u_clean}" if t_clean else u_clean)
    cfg.home_showcase_videos = "\n".join(showcase_lines)

    db.session.commit()
    flash("Configuración del Home y correo de contacto guardados correctamente.", "success")
    return redirect(url_for("admin.dashboard") + "#home")


# ── TAB 1: PLANES, LÍMITES Y SERVIDOR ────────────────────────────────
@admin_bp.post("/save-settings")
@admin_required
def save_settings():
    cfg = AppSetting.get_current()
    cfg.guest_max_videos = max(0, int(request.form.get("guest_max_videos", 1)))
    cfg.guest_max_seconds = max(5, int(request.form.get("guest_max_seconds", 30)))
    cfg.seconds_per_ad = max(1, int(request.form.get("seconds_per_ad", 15)))
    cfg.max_video_seconds = max(10, int(request.form.get("max_video_seconds", 180)))
    cfg.daily_user_limit = max(1, int(request.form.get("daily_user_limit", 10)))
    cfg.max_file_mb = max(10, int(request.form.get("max_file_mb", 150)))
    cfg.pro_style_extra_ads = max(0, int(request.form.get("pro_style_extra_ads", 1)))
    cfg.google_login_bonus_credits = max(0, int(request.form.get("google_login_bonus_credits", 2)))
    cfg.pro_monthly_price = float(request.form.get("pro_monthly_price", 9.99))
    cfg.pro_max_video_seconds = max(30, int(request.form.get("pro_max_video_seconds", 600)))
    cfg.pro_max_file_mb = max(50, int(request.form.get("pro_max_file_mb", 500)))
    cfg.max_concurrent_jobs = max(1, min(8, int(request.form.get("max_concurrent_jobs", 2))))
    cfg.watermark_guest = request.form.get("watermark_guest") == "1"
    cfg.watermark_logged_in = request.form.get("watermark_logged_in") == "1"

    db.session.commit()
    flash("Límites y configuración del servidor guardados.", "success")
    return redirect(url_for("admin.dashboard") + "#settings")


# ── TAB 2: GOOGLE OAUTH 2.0 & ACTIVACIÓN POR CORREO (SMTP) ───────────
@admin_bp.post("/save-auth-google")
@admin_required
def save_auth_google():
    cfg = AppSetting.get_current()
    cfg.google_client_id = request.form.get("google_client_id", "").strip()
    new_google_secret = request.form.get("google_client_secret", "").strip()
    if new_google_secret:
        cfg.google_client_secret = new_google_secret

    cfg.require_email_verification = request.form.get("require_email_verification") == "1"
    cfg.smtp_host = request.form.get("smtp_host", "smtp.gmail.com").strip()
    cfg.smtp_port = max(1, int(request.form.get("smtp_port", 587)))
    cfg.smtp_user = request.form.get("smtp_user", "").strip()
    new_smtp_pass = request.form.get("smtp_password", "").strip()
    if new_smtp_pass:
        cfg.smtp_password = new_smtp_pass
    cfg.smtp_from_name = request.form.get("smtp_from_name", "Karaoke Box Pro").strip()

    db.session.commit()
    flash("Configuración de Google OAuth y Correo SMTP guardada correctamente.", "success")
    return redirect(url_for("admin.dashboard") + "#auth")


@admin_bp.post("/test-email")
@admin_required
def test_smtp_email():
    to_email = request.form.get("test_email", "").strip()
    if not to_email:
        flash("Escribe un correo destinatario para la prueba.", "error")
        return redirect(url_for("admin.dashboard") + "#auth")

    ok, msg = send_email_sync(
        to_email,
        "Prueba SMTP · Activación de Cuentas Activa",
        """
        <div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;background:#12121a;color:#fff;padding:24px;border-radius:12px;border:1px solid #2a2a38;">
          <h3 style="color:#FFD400;margin-top:0;">¡Conexión SMTP Exitosa!</h3>
          <p style="color:#d4d4d8;line-height:1.6;">
            Tu servidor de correo está funcionando correctamente y ya puede enviar enlaces de activación a los usuarios que se registren con Google.
          </p>
        </div>
        """
    )
    flash(msg, "success" if ok else "error")
    return redirect(url_for("admin.dashboard") + "#auth")


# ── TAB 3: MONETIZACIÓN, POOL DE YOUTUBE & ADSENSE ───────────────────
@admin_bp.post("/save-ads")
@admin_required
def save_ads():
    cfg = AppSetting.get_current()
    cfg.ad_provider = request.form.get("ad_provider", "youtube").strip()
    cfg.ad_duration_seconds = max(5, int(request.form.get("ad_duration_seconds", 15)))

    raw_urls = request.form.getlist("ad_youtube_urls[]")
    clean_urls = [u.strip() for u in raw_urls if u.strip()]
    cfg.ad_youtube_url = "\n".join(clean_urls)

    cfg.adsense_client_id = request.form.get("adsense_client_id", "").strip()
    cfg.adsense_auto_ads = request.form.get("adsense_auto_ads") == "1"
    cfg.adsense_slot_id = request.form.get("adsense_slot_id", "").strip()
    cfg.adsense_slot_top = request.form.get("adsense_slot_top", "").strip()
    cfg.adsense_slot_bottom = request.form.get("adsense_slot_bottom", "").strip()
    cfg.ads_txt_extra = request.form.get("ads_txt_extra", "").strip()

    db.session.commit()
    flash(f"Configuración de Monetización guardada ({len(clean_urls)} video(s) en el pool de YouTube).", "success")
    return redirect(url_for("admin.dashboard") + "#ads")


# ── TAB 4: ESTILOS ───────────────────────────────────────────────────
@admin_bp.post("/save-style")
@admin_required
def save_style():
    style_id = request.form.get("style_id", "").strip()
    label = request.form.get("label", "").strip()
    cat = request.form.get("cat", "sliding").strip()
    desc = request.form.get("desc", "").strip()
    layout = request.form.get("layout", "slide_box").strip()
    font_size = int(request.form.get("font_size", 56))
    bg_type = request.form.get("bg_type", "none").strip()
    anim = request.form.get("anim", "none").strip()
    box_color = request.form.get("box_color", "#FFD400").strip()
    active_color = request.form.get("active_color", "#000000").strip()
    base_color = request.form.get("base_color", "#FFFFFF").strip()
    active_border = request.form.get("active_border", "#FFD400").strip()
    is_premium = request.form.get("is_premium") == "1"
    is_active = request.form.get("is_active") == "1"

    config = {
        "layout": layout,
        "font_size": font_size,
        "box_color": box_color,
        "box_alpha": "00",
        "base": {
            "color": base_color,
            "border": "#000000",
            "bg_type": "outline",
            "bord": 3.5,
            "shad": 2,
            "alpha": "00",
            "anim": "none",
        },
        "active": {
            "color": active_color,
            "border": active_border,
            "bg_type": bg_type,
            "bord": 8 if bg_type == "box" else 4,
            "shad": 2,
            "alpha": "00",
            "anim": anim,
        },
    }

    if style_id.isdigit():
        st = StylePreset.query.get_or_404(int(style_id))
        st.label = label
        st.cat = cat
        st.desc = desc
        st.config = config
        st.is_premium = is_premium
        st.is_active = is_active
        flash(f"Estilo '{label}' actualizado.", "success")
    else:
        raw_slug = request.form.get("slug", "").strip().lower()
        slug = re.sub(r"[^a-z0-9_]+", "_", raw_slug or label.lower()).strip("_")
        if not slug or StylePreset.query.filter_by(slug=slug).first():
            flash("El slug está vacío o ya existe otro estilo con ese identificador.", "error")
            return redirect(url_for("admin.dashboard") + "#styles")
        st = StylePreset(
            slug=slug,
            label=label,
            cat=cat,
            desc=desc,
            config=config,
            is_premium=is_premium,
            is_active=is_active,
        )
        db.session.add(st)
        flash(f"Estilo '{label}' creado.", "success")

    db.session.commit()
    return redirect(url_for("admin.dashboard") + "#styles")


@admin_bp.post("/styles/<int:style_id>/toggle")
@admin_required
def toggle_style(style_id: int):
    st = StylePreset.query.get_or_404(style_id)
    st.is_active = not st.is_active
    db.session.commit()
    flash(f"Visibilidad de '{st.label}' actualizada.", "success")
    return redirect(url_for("admin.dashboard") + "#styles")


# ── TAB 5: CÓDIGOS PROMOCIONALES ──────────────────────────────────────
@admin_bp.post("/create-promo")
@admin_required
def create_promo():
    code = request.form.get("code", "").strip().upper()
    reward_type = request.form.get("reward_type", "ad_credits")
    reward_value = float(request.form.get("reward_value", 10))
    max_uses = int(request.form.get("max_uses", 100))

    if not code or PromoCode.query.filter_by(code=code).first():
        flash("Código inválido o ya existente.", "error")
        return redirect(url_for("admin.dashboard") + "#promos")

    db.session.add(PromoCode(
        code=code,
        reward_type=reward_type,
        reward_value=reward_value,
        max_uses=max_uses,
        is_active=True,
    ))
    db.session.commit()
    flash(f"Código '{code}' creado.", "success")
    return redirect(url_for("admin.dashboard") + "#promos")


@admin_bp.post("/promos/<int:promo_id>/toggle")
@admin_required
def toggle_promo(promo_id: int):
    p = PromoCode.query.get_or_404(promo_id)
    p.is_active = not p.is_active
    db.session.commit()
    flash(f"Estado del código '{p.code}' actualizado.", "success")
    return redirect(url_for("admin.dashboard") + "#promos")


# ── TAB 6: USUARIOS (CREAR MANUAL, ACTIVAR CUENTA, PRO Y CRÉDITOS) ───
@admin_bp.post("/users/create")
@admin_required
def create_user():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()
    is_admin = request.form.get("is_admin") == "1"
    is_pro = request.form.get("is_pro") == "1"

    if not email or len(password) < 6:
        flash("Ingresa un correo válido y contraseña de al menos 6 caracteres.", "error")
        return redirect(url_for("admin.dashboard") + "#users")

    if User.query.filter_by(email=email).first():
        flash("Ya existe un usuario con ese correo.", "error")
        return redirect(url_for("admin.dashboard") + "#users")

    u = User(
        name=name or email.split("@")[0],
        email=email,
        email_verified=True,
        is_admin=is_admin,
        is_pro=is_pro,
        pro_expires_at=(datetime.utcnow() + timedelta(days=30)) if is_pro else None,
        ad_credits=5,
    )
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    flash(f"Usuario '{email}' creado y activado.", "success")
    return redirect(url_for("admin.dashboard") + "#users")


@admin_bp.post("/users/<int:user_id>/update")
@admin_required
def update_user(user_id: int):
    u = User.query.get_or_404(user_id)
    action = request.form.get("action", "")

    if action == "grant_pro":
        days = int(request.form.get("pro_days", 30))
        base = u.pro_expires_at if (u.pro_expires_at and u.pro_expires_at > datetime.utcnow()) else datetime.utcnow()
        u.is_pro = True
        u.pro_expires_at = base + timedelta(days=max(1, days))
        flash(f"Plan PRO activado para {u.email} (+{days} días).", "success")
    elif action == "revoke_pro":
        u.is_pro = False
        u.pro_expires_at = None
        flash(f"Plan PRO revocado para {u.email}.", "success")
    elif action == "credits":
        add_c = int(request.form.get("add_credits", 5))
        u.ad_credits = max(0, (u.ad_credits or 0) + add_c)
        flash(f"Créditos actualizados para {u.email} (Total: {u.ad_credits}).", "success")
    elif action == "verify_email":
        u.email_verified = True
        u.verification_token = None
        flash(f"Cuenta de {u.email} activada manualmente.", "success")

    db.session.commit()
    return redirect(url_for("admin.dashboard") + "#users")