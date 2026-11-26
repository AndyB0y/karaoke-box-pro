import secrets
from datetime import datetime, timedelta
from urllib.parse import urlencode
import requests
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models import User, AppSetting, PromoCode
from services.mailer import send_email_async
from config import Config

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def register_oauth(app):
    """Compatibilidad con app.py: las credenciales OAuth se leen dinámicamente desde AppSetting."""
    return None


def _get_google_creds():
    st = AppSetting.get_current()
    cid = (st.google_client_id or Config.GOOGLE_CLIENT_ID or "").strip()
    csec = (st.google_client_secret or Config.GOOGLE_CLIENT_SECRET or "").strip()
    return cid, csec


def _send_verification_email(user: User):
    token = secrets.token_urlsafe(32)
    user.verification_token = token
    db.session.commit()

    verify_url = url_for("auth.verify_email", token=token, _external=True)
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:520px;margin:0 auto;background:#12121a;color:#fff;padding:28px;border-radius:14px;border:1px solid #2a2a38;">
      <h2 style="color:#FFD400;margin-top:0;">Activa tu cuenta</h2>
      <p style="color:#d4d4d8;line-height:1.6;">Hola <strong>{user.name or user.email}</strong>,</p>
      <p style="color:#d4d4d8;line-height:1.6;">Gracias por registrarte con Google. Haz clic en el siguiente botón para confirmar tu correo electrónico y activar tu cuenta:</p>
      <p style="text-align:center;margin:26px 0;">
        <a href="{verify_url}" style="background:#FFD400;color:#000;text-decoration:none;padding:12px 24px;border-radius:10px;font-weight:bold;display:inline-block;">
          Activar mi Cuenta
        </a>
      </p>
      <p style="font-size:12px;color:#8c8c9e;">Si el botón no funciona, copia y pega este enlace en tu navegador:<br>{verify_url}</p>
    </div>
    """
    send_email_async(user.email, "Activa tu cuenta · Verificación de correo", html)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("public.index"))

    cid, csec = _get_google_creds()
    google_enabled = bool(cid and csec)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Correo o contraseña incorrectos.", "error")
            return render_template("auth/login.html", google_enabled=google_enabled)

        setting = AppSetting.get_current()
        if setting.require_email_verification and not user.email_verified and not user.is_admin:
            flash("Tu cuenta aún no está activada. Revisa tu correo o solicita un nuevo enlace.", "error")
            return render_template("auth/login.html", google_enabled=google_enabled, unverified_email=user.email)

        login_user(user, remember=True)
        flash(f"¡Bienvenido de nuevo, {user.name or user.email}!", "success")
        return redirect(url_for("public.index"))

    return render_template("auth/login.html", google_enabled=google_enabled)


@auth_bp.get("/verify/<token>")
def verify_email(token: str):
    user = User.query.filter_by(verification_token=token).first()
    if not user:
        flash("El enlace de activación es inválido o ya fue utilizado.", "error")
        return redirect(url_for("auth.login"))

    user.email_verified = True
    user.verification_token = None
    db.session.commit()
    login_user(user, remember=True)
    flash("¡Tu cuenta ha sido activada correctamente! Bienvenido.", "success")
    return redirect(url_for("public.index"))


@auth_bp.post("/resend-verification")
def resend_verification():
    email = request.form.get("email", "").strip().lower()
    user = User.query.filter_by(email=email).first()
    if user and not user.email_verified:
        _send_verification_email(user)
    flash("Si el correo existe y está pendiente de activación, te enviamos un nuevo enlace.", "success")
    return redirect(url_for("auth.login"))


# ── GOOGLE OAUTH 2.0 (REGISTRO E INICIO DE SESIÓN) ───────────────────
@auth_bp.get("/google")
def google_login():
    cid, csec = _get_google_creds()
    if not cid or not csec:
        flash("El inicio de sesión con Google aún no está configurado por el administrador.", "error")
        return redirect(url_for("auth.login"))

    state = secrets.token_urlsafe(24)
    session["google_oauth_state"] = state
    redirect_uri = url_for("auth.google_callback", _external=True)

    params = {
        "client_id": cid,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
    }
    return redirect("https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params))


@auth_bp.get("/google/callback")
def google_callback():
    cid, csec = _get_google_creds()
    if not cid or not csec:
        flash("Google OAuth no está configurado.", "error")
        return redirect(url_for("auth.login"))

    if request.args.get("error"):
        flash("Cancelaste o falló la autorización con Google.", "error")
        return redirect(url_for("auth.login"))

    state = request.args.get("state", "")
    expected_state = session.pop("google_oauth_state", None)
    if not state or state != expected_state:
        flash("Sesión de seguridad inválida. Intenta iniciar sesión con Google nuevamente.", "error")
        return redirect(url_for("auth.login"))

    code = request.args.get("code", "")
    redirect_uri = url_for("auth.google_callback", _external=True)

    try:
        token_res = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": cid,
                "client_secret": csec,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            },
            timeout=15,
        )
        token_data = token_res.json()
        access_token = token_data.get("access_token")
        if not access_token:
            flash("No se pudo obtener el token de Google. Verifica Client ID y Client Secret.", "error")
            return redirect(url_for("auth.login"))

        info_res = requests.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15,
        )
        profile = info_res.json()
        email = (profile.get("email") or "").strip().lower()
        google_sub = profile.get("sub")
        name = profile.get("name") or (email.split("@")[0] if email else "Usuario")

        if not email:
            flash("Google no devolvió una dirección de correo válida.", "error")
            return redirect(url_for("auth.login"))

        setting = AppSetting.get_current()
        needs_verify = bool(setting.require_email_verification and setting.smtp_user and setting.smtp_password)
        user = User.query.filter_by(email=email).first()

        if not user:
            bonus = int(setting.google_login_bonus_credits or 0)
            user = User(
                email=email,
                name=name,
                google_id=google_sub,
                email_verified=not needs_verify,
                ad_credits=bonus,
            )
            db.session.add(user)
            db.session.commit()

            if needs_verify:
                _send_verification_email(user)
                flash(f"¡Cuenta creada! Te enviamos un correo a {email} con el enlace para activar tu cuenta.", "success")
                return render_template("auth/login.html", google_enabled=True, unverified_email=email)

            login_user(user, remember=True)
            flash(f"¡Bienvenido {name}! Cuenta creada con Google (+{bonus} créditos de regalo).", "success")
            return redirect(url_for("public.index"))

        if not user.google_id and google_sub:
            user.google_id = google_sub
            db.session.commit()

        if setting.require_email_verification and not user.email_verified and not user.is_admin:
            flash("Tu cuenta aún está pendiente de activación. Revisa tu bandeja de entrada o reenvía el enlace.", "error")
            return render_template("auth/login.html", google_enabled=True, unverified_email=user.email)

        login_user(user, remember=True)
        flash(f"¡Hola de nuevo, {user.name or name}!", "success")
        return redirect(url_for("public.index"))
    except Exception as e:
        print(f">>> [GOOGLE OAUTH ERROR] {e}")
        flash("Error al conectar con Google. Revisa la configuración OAuth en el Admin.", "error")
        return redirect(url_for("auth.login"))


@auth_bp.get("/profile")
@login_required
def profile():
    current_user.sync_daily_reset()
    setting = AppSetting.get_current()
    return render_template("auth/profile.html", setting=setting)


@auth_bp.get("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.", "success")
    return redirect(url_for("public.index"))


@auth_bp.post("/ad/reward")
@login_required
def ad_reward():
    current_user.ad_credits = (current_user.ad_credits or 0) + 1
    db.session.commit()
    return jsonify({"ok": True, "credits": current_user.ad_credits})


@auth_bp.post("/promo/redeem")
@login_required
def redeem_promo():
    code_str = request.form.get("code", "").strip().upper()
    promo = PromoCode.query.filter_by(code=code_str, is_active=True).first()
    if not promo or promo.used_count >= promo.max_uses:
        return jsonify({"ok": False, "msg": "Código inválido o agotado."}), 400

    promo.used_count += 1
    if promo.reward_type == "ad_credits":
        current_user.ad_credits = (current_user.ad_credits or 0) + int(promo.reward_value)
        db.session.commit()
        return jsonify({
            "ok": True,
            "credits": current_user.ad_credits,
            "msg": f"¡+{int(promo.reward_value)} créditos acreditados!",
        })

    if promo.reward_type == "pro_days":
        base = current_user.pro_expires_at if (current_user.pro_expires_at and current_user.pro_expires_at > datetime.utcnow()) else datetime.utcnow()
        current_user.is_pro = True
        current_user.pro_expires_at = base + timedelta(days=int(promo.reward_value))
        db.session.commit()
        return jsonify({
            "ok": True,
            "is_pro": True,
            "msg": f"¡Plan PRO activado por {int(promo.reward_value)} días!",
        })

    db.session.commit()
    return jsonify({"ok": True, "msg": "Código canjeado."})