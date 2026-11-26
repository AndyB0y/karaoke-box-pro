import math
import os
import shutil
import subprocess
import tempfile
import json
import time
import queue
import threading
import uuid
import traceback
import wave
from datetime import date
import numpy as np
from flask import Blueprint, render_template, request, send_file, Response, jsonify, session, flash, redirect, url_for, make_response
from flask_login import current_user, login_required
from extensions import db
from models import StylePreset, UserStyle, AppSetting
from config import Config
from services.mailer import send_email_async
from services.font_manager import AVAILABLE_FONTS, resolve_font
from services.video_engine import (
    JOBS, JOBS_LOCK, get_model, ffprobe_size, ffprobe_duration,
    format_word_text, group_lines, build_ass
)
from services.security_guard import (
    get_client_ip, is_ip_banned, check_rate_limit, add_suspicion,
    get_guest_ip_usage_today, increment_guest_ip_usage_today
)

public_bp = Blueprint("public", __name__)

CATEGORIES = [
    {"id": "all", "icon": "fa-solid fa-layer-group", "label": "Todos"},
    {"id": "my_pro", "icon": "fa-solid fa-crown", "label": "Mis Estilos PRO"},
    {"id": "sliding", "icon": "fa-solid fa-sliders", "label": "Caja Deslizante"},
    {"id": "boxes", "icon": "fa-solid fa-square", "label": "Caja por Palabra"},
    {"id": "glow_text", "icon": "fa-solid fa-wand-magic-sparkles", "label": "Neón & Texto"},
    {"id": "dynamic", "icon": "fa-solid fa-bolt", "label": "Impacto / Single"},
    {"id": "viral", "icon": "fa-solid fa-fire", "label": "Virales & Gaming"},
]

ACTIVE_RENDERS = 0
PRIORITY_QUEUE = []
STANDARD_QUEUE = []
QUEUE_LOCK = threading.Lock()
MAX_QUEUE_WAITING = 15


def _cleanup_expired_jobs_loop():
    while True:
        time.sleep(900)
        now = time.time()
        to_remove = []
        with JOBS_LOCK:
            for jid, job in list(JOBS.items()):
                if now - job.get("created_at", now) > 2700:
                    to_remove.append((jid, job.get("tmp")))
                    del JOBS[jid]
        for _, tmp_dir in to_remove:
            if tmp_dir and os.path.isdir(tmp_dir):
                shutil.rmtree(tmp_dir, ignore_errors=True)


threading.Thread(target=_cleanup_expired_jobs_loop, daemon=True).start()


def _parse_daily_cookie(raw_val: str, today_str: str) -> int:
    if not raw_val or ":" not in raw_val:
        return 0
    d_part, c_part = raw_val.split(":", 1)
    if d_part != today_str:
        return 0
    try:
        return int(c_part)
    except ValueError:
        return 0


def get_guest_used_today() -> int:
    today_str = date.today().isoformat()
    sess_val = _parse_daily_cookie(str(session.get("guest_daily_usage", "")), today_str)
    cookie_val = _parse_daily_cookie(request.cookies.get("kb_guest_daily", ""), today_str)
    ip_val = get_guest_ip_usage_today(get_client_ip())
    return max(sess_val, cookie_val, ip_val)


def get_user_credits() -> int:
    if current_user.is_authenticated:
        return int(current_user.ad_credits or 0)
    return 0


def record_user_generation(ads_to_deduct: int):
    if not current_user.is_authenticated:
        return
    current_user.sync_daily_reset()
    if ads_to_deduct > 0:
        current_user.ad_credits = max(0, (current_user.ad_credits or 0) - ads_to_deduct)
    current_user.videos_today = (current_user.videos_today or 0) + 1
    current_user.total_videos_generated = (current_user.total_videos_generated or 0) + 1
    db.session.commit()


def run_job(job_id: str, max_concurrent: int = 2):
    global ACTIVE_RENDERS

    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job:
        return

    q = job["queue"]
    tmp = job["tmp"]
    preset = job["preset"]
    custom = job["custom"]
    is_priority = bool(job.get("is_priority", False))
    add_watermark = job.get("watermark", False)

    def emit(ev):
        q.put(ev)

    with QUEUE_LOCK:
        if is_priority:
            PRIORITY_QUEUE.append(job_id)
        else:
            STANDARD_QUEUE.append(job_id)

    acquired = False
    try:
        while not acquired:
            if job["cancelled"]:
                return
            with QUEUE_LOCK:
                can_run = ACTIVE_RENDERS < max(1, max_concurrent)
                is_next = False
                pos = 1

                if PRIORITY_QUEUE:
                    if is_priority and PRIORITY_QUEUE[0] == job_id:
                        is_next = True
                    elif is_priority:
                        pos = PRIORITY_QUEUE.index(job_id) + 1
                    else:
                        pos = len(PRIORITY_QUEUE) + STANDARD_QUEUE.index(job_id) + 1
                else:
                    if not is_priority and STANDARD_QUEUE and STANDARD_QUEUE[0] == job_id:
                        is_next = True
                    elif not is_priority:
                        pos = STANDARD_QUEUE.index(job_id) + 1

                if can_run and is_next:
                    if is_priority:
                        PRIORITY_QUEUE.remove(job_id)
                    else:
                        STANDARD_QUEUE.remove(job_id)
                    ACTIVE_RENDERS += 1
                    acquired = True

            if not acquired:
                tier_label = "Cola Prioritaria PRO" if is_priority else "Cola Estándar"
                emit({"type": "status", "msg": f"{tier_label} · Turno #{pos} en espera…", "pct": 2})
                time.sleep(1.2)

        if job["cancelled"]:
            return

        emit({"type": "status", "msg": "Analizando video…", "pct": 4})
        W, H = ffprobe_size(job["video_path"])
        is_vertical = H > W

        emit({"type": "status", "msg": "Extrayendo audio y transcribiendo con IA…", "pct": 8})
        audio_wav_path = os.path.join(tmp, "audio.wav")
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-i", job["video_path"], "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", audio_wav_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
        except subprocess.CalledProcessError:
            job["error"] = "El video no contiene una pista de audio válida."
            emit({"type": "error", "msg": job["error"]})
            return

        with wave.open(audio_wav_path, "rb") as wf:
            raw_frames = wf.readframes(wf.getnframes())
            audio_np = np.frombuffer(raw_frames, dtype=np.int16).astype(np.float32) / 32768.0

        if audio_np.size == 0:
            job["error"] = "La pista de audio del video está vacía."
            emit({"type": "error", "msg": job["error"]})
            return

        segments, _ = get_model().transcribe(
            audio_np, word_timestamps=True, language="es", vad_filter=True
        )
        words = []
        uppercase = bool(custom.get("uppercase", False))
        strip_punct = bool(custom.get("strip_punct", False))

        for seg in segments:
            if job["cancelled"]:
                return
            for w in seg.words:
                raw_w = w.word.strip()
                if not raw_w:
                    continue
                clean_w = format_word_text(raw_w, uppercase=uppercase, strip_punct=strip_punct)
                if not clean_w:
                    continue
                wd = {
                    "word": clean_w,
                    "start": w.start,
                    "end": max(w.end, w.start + 0.05),
                }
                words.append(wd)
                emit({"type": "word", "word": wd["word"], "t": round(wd["start"], 2), "n": len(words)})

        if not words:
            job["error"] = "No se detectó voz en el video."
            emit({"type": "error", "msg": job["error"]})
            return
        if job["cancelled"]:
            return

        emit({"type": "status", "msg": f"{len(words)} palabras detectadas · generando subtítulos…", "pct": 55})

        chosen_font_id = custom.get("font_id") or preset.get("font_id") or "dejavu"
        if not is_priority:
            chosen_font_id = "dejavu"

        default_font = resolve_font("dejavu")
        shutil.copy(default_font["path"], tmp)

        font_meta = resolve_font(chosen_font_id)
        if font_meta["path"] != default_font["path"]:
            shutil.copy(font_meta["path"], tmp)

        if is_vertical:
            lines = group_lines(words, max_words=3, max_gap=0.55, max_chars=15)
        else:
            lines = group_lines(words, max_words=4, max_gap=0.6, max_chars=24)

        ass_path = os.path.join(tmp, "subs.ass")
        with open(ass_path, "w", encoding="utf-8") as fh:
            fh.write(build_ass(lines, W, H, preset, custom=custom, font_meta=font_meta))

        if job["cancelled"]:
            return

        emit({"type": "status", "msg": "Renderizando video final…", "pct": 75})
        vf_chain = "ass=subs.ass:fontsdir=."
        if add_watermark:
            wm_text = Config.SITE_NAME.replace(":", "").replace("'", "")
            vf_chain += (
                f",drawtext=fontfile=DejaVuSans-Bold.ttf:text='{wm_text}':"
                f"fontcolor=white@0.45:fontsize=22:x=w-tw-24:y=24:shadowcolor=black@0.6:shadowx=2:shadowy=2"
            )

        threads_count = "4" if is_priority else "2"
        cmd = [
            "ffmpeg", "-y", "-threads", threads_count, "-i", "in.mp4",
            "-vf", vf_chain,
            "-c:a", "copy", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "out.mp4",
        ]

        proc = subprocess.Popen(cmd, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        job["proc"] = proc
        _, err = proc.communicate()
        job["proc"] = None

        if job["cancelled"]:
            return

        if proc.returncode != 0:
            err_str = err.decode(errors="ignore")
            print(f">>> [ERROR] [{job_id}] FFmpeg falló:\n{err_str}")
            job["error"] = "FFmpeg falló al renderizar el video."
            emit({"type": "error", "msg": job["error"]})
            return

        out_file = os.path.join(tmp, "out.mp4")
        if not os.path.isfile(out_file):
            job["error"] = "No se generó el archivo de salida."
            emit({"type": "error", "msg": job["error"]})
            return

        job["output_path"] = out_file
        job["word_count"] = len(words)
        emit({
            "type": "done",
            "job_id": job_id,
            "preview_url": f"/download/{job_id}",
            "download_url": f"/download_attachment/{job_id}",
            "words": len(words),
        })
    except Exception as e:
        traceback.print_exc()
        job["error"] = f"{type(e).__name__}: {e}"
        emit({"type": "error", "msg": job["error"]})
    finally:
        with QUEUE_LOCK:
            if job_id in PRIORITY_QUEUE:
                PRIORITY_QUEUE.remove(job_id)
            if job_id in STANDARD_QUEUE:
                STANDARD_QUEUE.remove(job_id)
            if acquired:
                ACTIVE_RENDERS = max(0, ACTIVE_RENDERS - 1)


# ── PÁGINA DE INICIO (HOME COMERCIAL CONFIGURABLE) ───────────────────
@public_bp.get("/")
def index():
    setting = AppSetting.get_current()
    total_styles = StylePreset.query.filter_by(is_active=True).count()
    return render_template("home.html", setting=setting, total_styles=total_styles)


# ── ESTUDIO DE CREACIÓN DE SUBTÍTULOS ────────────────────────────────
@public_bp.get("/estudio")
def studio():
    db_styles = StylePreset.query.filter_by(is_active=True).order_by(StylePreset.id.asc()).all()
    presets_dict = {}

    is_pro = False
    is_admin = False
    videos_today = 0
    total_videos = 0
    if current_user.is_authenticated:
        current_user.sync_daily_reset()
        is_pro = current_user.has_active_pro
        is_admin = bool(current_user.is_admin)
        videos_today = int(current_user.videos_today or 0)
        total_videos = int(current_user.total_videos_generated or 0)
        if is_pro:
            custom_styles = UserStyle.query.filter_by(user_id=current_user.id).order_by(UserStyle.id.desc()).all()
            for ust in custom_styles:
                d = ust.to_dict()
                presets_dict[d["id"]] = d

    for st in db_styles:
        presets_dict[st.slug] = st.to_dict()

    setting = AppSetting.get_current()
    guest_used = get_guest_used_today()
    active_client_id = (setting.adsense_client_id or Config.ADSENSE_CLIENT_ID or "").strip()

    usage_info = {
        "is_authenticated": current_user.is_authenticated,
        "is_pro": is_pro,
        "is_admin": is_admin,
        "credits": get_user_credits(),
        "videos_today": videos_today,
        "total_videos": total_videos,
        "daily_user_limit": setting.daily_user_limit,
        "max_file_mb": setting.pro_max_file_mb if is_pro else setting.max_file_mb,
        "max_video_seconds": setting.pro_max_video_seconds if is_pro else setting.max_video_seconds,
        "guest_used": guest_used,
        "guest_max_videos": setting.guest_max_videos,
        "guest_max_seconds": setting.guest_max_seconds,
        "seconds_per_ad": setting.seconds_per_ad,
        "pro_style_extra_ads": setting.pro_style_extra_ads,
        "ad_provider": setting.ad_provider,
        "ad_duration_seconds": setting.ad_duration_seconds,
        "ad_youtube_id": setting.youtube_video_id,
        "ad_youtube_ids": setting.youtube_video_ids,
        "adsense_client_id": active_client_id,
        "adsense_slot_id": setting.adsense_slot_id,
    }
    return render_template(
        "index.html",
        presets=presets_dict,
        categories=CATEGORIES,
        fonts=AVAILABLE_FONTS,
        usage_info=usage_info,
        setting=setting,
    )


# ── API EXCLUSIVA PRO: GUARDAR Y ELIMINAR ESTILOS PROPIOS ───────────────
@public_bp.post("/pro/styles/save")
@login_required
def save_pro_custom_style():
    if not current_user.has_active_pro:
        return jsonify({"ok": False, "msg": "Función exclusiva del Plan PRO Ilimitado."}), 403

    label = request.form.get("label", "").strip()[:80]
    if not label:
        return jsonify({"ok": False, "msg": "Escribe un nombre para tu estilo."}), 400

    layout = request.form.get("layout", "slide_box").strip()
    if layout not in ("slide_box", "slide_underline", "line", "progressive", "single"):
        layout = "slide_box"

    bg_type = request.form.get("bg_type", "none").strip()
    if bg_type not in ("none", "box", "outline", "glow", "shadow"):
        bg_type = "none"

    anim = request.form.get("anim", "pop").strip()
    if anim not in ("none", "pop", "bounce", "fade"):
        anim = "none"

    font_id = request.form.get("font_id", "montserrat").strip()
    if font_id not in AVAILABLE_FONTS:
        font_id = "dejavu"

    box_color = request.form.get("box_color", "#FFD400").strip()
    active_color = request.form.get("active_color", "#000000").strip()
    base_color = request.form.get("base_color", "#FFFFFF").strip()
    active_border = request.form.get("active_border", "#FFD400").strip()
    font_size = max(38, min(96, int(request.form.get("font_size", 58))))

    config = {
        "layout": layout,
        "font_size": font_size,
        "font_id": font_id,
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

    style_db_id = request.form.get("db_id", "").strip()
    if style_db_id.isdigit():
        ust = UserStyle.query.filter_by(id=int(style_db_id), user_id=current_user.id).first()
        if not ust:
            return jsonify({"ok": False, "msg": "Estilo no encontrado."}), 404
        ust.label = label
        ust.desc = f"Estilo PRO · Fuente {AVAILABLE_FONTS[font_id]['label'].split('(')[0].strip()}"
        ust.config = config
    else:
        count = UserStyle.query.filter_by(user_id=current_user.id).count()
        if count >= 12:
            return jsonify({"ok": False, "msg": "Alcanzaste el máximo de 12 estilos propios guardados."}), 400
        ust = UserStyle(
            user_id=current_user.id,
            label=label,
            cat="my_pro",
            desc=f"Estilo PRO · Fuente {AVAILABLE_FONTS[font_id]['label'].split('(')[0].strip()}",
            config=config,
        )
        db.session.add(ust)

    db.session.commit()
    return jsonify({"ok": True, "preset": ust.to_dict(), "msg": f"Estilo '{label}' guardado en Mis Estilos PRO."})


@public_bp.post("/pro/styles/delete/<int:style_id>")
@login_required
def delete_pro_custom_style(style_id: int):
    ust = UserStyle.query.filter_by(id=style_id, user_id=current_user.id).first()
    if not ust:
        return jsonify({"ok": False, "msg": "No encontrado."}), 404
    db.session.delete(ust)
    db.session.commit()
    return jsonify({"ok": True})


@public_bp.get("/planes")
def pricing():
    setting = AppSetting.get_current()
    return render_template("pricing.html", setting=setting)


@public_bp.post("/start")
def start():
    client_ip = get_client_ip()

    banned, rem_sec = is_ip_banned(client_ip)
    if banned:
        return jsonify({
            "error": f"Actividad sospechosa detectada desde tu IP. Acceso bloqueado por {max(1, rem_sec // 60)} min."
        }), 429

    if check_rate_limit(client_ip, max_per_minute=6):
        add_suspicion(client_ip, 4, "Exceso de peticiones/minuto en /start")
        return jsonify({"error": "Demasiadas peticiones seguidas. Espera un momento antes de intentar de nuevo."}), 429

    try:
        setting = AppSetting.get_current()
        is_pro_user = bool(current_user.is_authenticated and current_user.has_active_pro)

        with QUEUE_LOCK:
            total_waiting = len(PRIORITY_QUEUE) + len(STANDARD_QUEUE)
            if not is_pro_user and total_waiting >= MAX_QUEUE_WAITING:
                return jsonify({
                    "error": "La cola gratuita está llena en este momento. Intenta en 1 minuto o pásate al Plan PRO con Cola Prioritaria."
                }), 503

        pending_job_id = request.form.get("pending_job_id", "").strip()

        if pending_job_id:
            if not current_user.is_authenticated:
                return jsonify({"require_login": True, "reason": "Inicia sesión para continuar."}), 401

            current_user.sync_daily_reset()
            if not is_pro_user and (current_user.videos_today or 0) >= setting.daily_user_limit:
                return jsonify({
                    "error": f"Alcanzaste tu límite diario de {setting.daily_user_limit} videos. Pásate a PRO para generaciones ilimitadas."
                }), 429

            with JOBS_LOCK:
                job = JOBS.get(pending_job_id)
            if not job or job.get("owner_id") != current_user.id:
                add_suspicion(client_ip, 3, f"Intento de reclamar pending_job_id ajeno o inválido ({pending_job_id})")
                return jsonify({"error": "La sesión del video expiró, súbelo nuevamente."}), 404

            ads_required = job["ads_required"]
            credits = get_user_credits()
            if credits < ads_required:
                return jsonify({
                    "require_ad": True,
                    "pending_job_id": pending_job_id,
                    "duration_sec": job["duration_sec"],
                    "ads_required": ads_required,
                    "missing_ads": ads_required - credits,
                    "seconds_per_ad": setting.seconds_per_ad,
                }), 402

            record_user_generation(ads_required)
            threading.Thread(
                target=run_job, args=(pending_job_id, setting.max_concurrent_jobs), daemon=True
            ).start()
            return jsonify({
                "job_id": pending_job_id,
                "credits_left": get_user_credits(),
                "videos_today": current_user.videos_today,
            })

        if "video" not in request.files:
            add_suspicion(client_ip, 2, "POST /start sin campo de archivo video")
            return jsonify({"error": "No se envió ningún archivo de video."}), 400
        f = request.files["video"]
        if not f.filename:
            return jsonify({"error": "El archivo no tiene nombre."}), 400

        allowed_mb = setting.pro_max_file_mb if is_pro_user else setting.max_file_mb
        f.seek(0, os.SEEK_END)
        file_size_mb = f.tell() / (1024 * 1024)
        f.seek(0)
        if file_size_mb > allowed_mb:
            return jsonify({
                "error": f"El archivo pesa {file_size_mb:.1f} MB y tu límite actual es {allowed_mb} MB."
            }), 413

        if not current_user.is_authenticated:
            if get_guest_used_today() >= setting.guest_max_videos:
                return jsonify({
                    "require_login": True,
                    "reason": f"Ya utilizaste tu {setting.guest_max_videos} generación gratuita de hoy (hasta {setting.guest_max_seconds}s). Inicia sesión para seguir gratis con anuncios o vuelve mañana.",
                }), 401
        else:
            current_user.sync_daily_reset()
            if not is_pro_user and (current_user.videos_today or 0) >= setting.daily_user_limit:
                return jsonify({
                    "error": f"Alcanzaste el límite diario de {setting.daily_user_limit} videos en el plan gratuito. Actualiza a PRO para acceso ilimitado sin espera."
                }), 429

        preset_slug = request.form.get("preset", "slide_box_yellow").strip()
        preset_dict = None
        is_premium_style = False

        if preset_slug.startswith("user_") and is_pro_user:
            raw_uid = preset_slug.replace("user_", "", 1)
            if raw_uid.isdigit():
                ust = UserStyle.query.filter_by(id=int(raw_uid), user_id=current_user.id).first()
                if ust:
                    preset_dict = ust.to_dict()

        if not preset_dict:
            st_obj = StylePreset.query.filter_by(slug=preset_slug, is_active=True).first()
            if not st_obj:
                st_obj = StylePreset.query.filter_by(is_active=True).first()
            preset_dict = st_obj.to_dict()
            is_premium_style = bool(st_obj.is_premium)

        job_id = uuid.uuid4().hex[:12]
        tmp = tempfile.mkdtemp(prefix=f"karaoke_{job_id}_")
        video_path = os.path.join(tmp, "in.mp4")
        f.save(video_path)

        try:
            W, H = ffprobe_size(video_path)
            duration_sec = ffprobe_duration(video_path)
            if W <= 0 or H <= 0 or duration_sec <= 0.1:
                raise ValueError("Stream de video inválido")
        except Exception:
            shutil.rmtree(tmp, ignore_errors=True)
            add_suspicion(client_ip, 3, f"Subida de archivo no válido o corrupto ({f.filename})")
            return jsonify({"error": "El archivo subido no es un video válido o está dañado."}), 400

        # ── NIVEL 1: INVITADO ────────────────────────────────────────
        if not current_user.is_authenticated:
            if duration_sec > setting.guest_max_seconds:
                shutil.rmtree(tmp, ignore_errors=True)
                return jsonify({
                    "require_login": True,
                    "reason": f"Tu video dura {int(duration_sec)}s. Como invitado tienes 1 generación diaria gratuita de hasta {setting.guest_max_seconds}s. Inicia sesión para procesar videos largos.",
                }), 401

            today_str = date.today().isoformat()
            new_guest_count = get_guest_used_today() + 1
            daily_token = f"{today_str}:{new_guest_count}"
            session["guest_daily_usage"] = daily_token
            increment_guest_ip_usage_today(client_ip)

            custom = {
                "y_pct": max(5, min(85, float(request.form.get("y_pct", 22)))),
                "size_pct": max(60, min(150, float(request.form.get("size_pct", 100)))),
                "accent_color": request.form.get("accent_color", "").strip(),
                "uppercase": request.form.get("uppercase") == "1",
                "strip_punct": request.form.get("strip_punct") == "1",
                "font_id": "dejavu",
            }
            job = {
                "queue": queue.Queue(),
                "tmp": tmp,
                "cancelled": False,
                "proc": None,
                "output_path": None,
                "word_count": 0,
                "error": None,
                "preset": preset_dict,
                "custom": custom,
                "is_priority": False,
                "watermark": bool(setting.watermark_guest),
                "video_path": video_path,
                "duration_sec": round(duration_sec, 1),
                "ads_required": 0,
                "owner_id": None,
                "created_at": time.time(),
            }
            with JOBS_LOCK:
                JOBS[job_id] = job

            threading.Thread(
                target=run_job, args=(job_id, setting.max_concurrent_jobs), daemon=True
            ).start()
            resp = make_response(jsonify({
                "job_id": job_id,
                "guest_used": new_guest_count,
                "guest_max_videos": setting.guest_max_videos,
            }))
            resp.set_cookie("kb_guest_daily", daily_token, max_age=60 * 60 * 36, samesite="Lax")
            return resp

        # ── NIVEL 2 Y 3: USUARIO REGISTRADO ──────────────────────────
        max_dur = setting.pro_max_video_seconds if is_pro_user else setting.max_video_seconds
        if duration_sec > max_dur:
            shutil.rmtree(tmp, ignore_errors=True)
            return jsonify({
                "error": f"El video dura {int(duration_sec)}s y el máximo de tu plan es {max_dur}s."
            }), 400

        if is_pro_user:
            ads_required = 0
        else:
            base_ads = max(1, math.ceil(duration_sec / max(1, setting.seconds_per_ad)))
            extra_ads = setting.pro_style_extra_ads if is_premium_style else 0
            ads_required = base_ads + extra_ads

        req_font_id = request.form.get("font_id", "").strip() or preset_dict.get("font_id") or "dejavu"
        if not is_pro_user or req_font_id not in AVAILABLE_FONTS:
            req_font_id = "dejavu"

        custom = {
            "y_pct": max(5, min(85, float(request.form.get("y_pct", 22)))),
            "size_pct": max(60, min(150, float(request.form.get("size_pct", 100)))),
            "accent_color": request.form.get("accent_color", "").strip(),
            "uppercase": request.form.get("uppercase") == "1",
            "strip_punct": request.form.get("strip_punct") == "1",
            "font_id": req_font_id,
        }

        job = {
            "queue": queue.Queue(),
            "tmp": tmp,
            "cancelled": False,
            "proc": None,
            "output_path": None,
            "word_count": 0,
            "error": None,
            "preset": preset_dict,
            "custom": custom,
            "is_priority": is_pro_user,
            "watermark": False if is_pro_user else bool(setting.watermark_logged_in),
            "video_path": video_path,
            "duration_sec": round(duration_sec, 1),
            "ads_required": ads_required,
            "owner_id": current_user.id,
            "created_at": time.time(),
        }
        with JOBS_LOCK:
            JOBS[job_id] = job

        credits = get_user_credits()
        if not is_pro_user and credits < ads_required:
            return jsonify({
                "require_ad": True,
                "pending_job_id": job_id,
                "duration_sec": round(duration_sec, 1),
                "ads_required": ads_required,
                "missing_ads": ads_required - credits,
                "seconds_per_ad": setting.seconds_per_ad,
            }), 402

        record_user_generation(ads_required)
        threading.Thread(
            target=run_job, args=(job_id, setting.max_concurrent_jobs), daemon=True
        ).start()
        return jsonify({
            "job_id": job_id,
            "credits_left": get_user_credits(),
            "videos_today": current_user.videos_today,
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@public_bp.get("/status/<job_id>")
def job_status(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job:
        return jsonify({"status": "not_found"}), 404
    if job.get("error"):
        return jsonify({"status": "error", "msg": job["error"]})
    out_path = job.get("output_path")
    if out_path and os.path.isfile(out_path):
        return jsonify({
            "status": "done",
            "job_id": job_id,
            "preview_url": f"/download/{job_id}",
            "download_url": f"/download_attachment/{job_id}",
            "words": job.get("word_count", 0),
        })
    return jsonify({"status": "running"})


@public_bp.get("/stream/<job_id>")
def stream(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job:
        return "Job no encontrado", 404

    def gen():
        q = job["queue"]
        while True:
            try:
                ev = q.get(timeout=15)
                yield f"data: {json.dumps(ev)}\n\n"
                if ev["type"] in ("done", "error", "cancelled"):
                    time.sleep(0.5)
                    break
            except queue.Empty:
                yield f'data: {json.dumps({"type": "ping"})}\n\n'

    return Response(
        gen(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"},
    )


@public_bp.post("/cancel/<job_id>")
def cancel(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job:
        return "", 404
    job["cancelled"] = True
    if job["proc"]:
        try:
            job["proc"].terminate()
        except Exception:
            pass
    job["queue"].put({"type": "cancelled"})
    return "", 204


@public_bp.get("/download/<job_id>")
def download(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    out_path = job.get("output_path") if job else None
    if not out_path or not os.path.isfile(out_path):
        return "Video no disponible o expirado", 404
    return send_file(out_path, as_attachment=False, download_name="karaoke.mp4", mimetype="video/mp4", conditional=True)


@public_bp.get("/download_attachment/<job_id>")
def download_attachment(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    out_path = job.get("output_path") if job else None
    if not out_path or not os.path.isfile(out_path):
        return "Video no disponible o expirado", 404
    return send_file(out_path, as_attachment=True, download_name="karaoke.mp4", mimetype="video/mp4")


@public_bp.get("/privacidad")
def privacy():
    setting = AppSetting.get_current()
    return render_template("legal/page.html", page_type="privacy", title="Política de Privacidad", setting=setting)


@public_bp.get("/terminos")
def terms():
    setting = AppSetting.get_current()
    return render_template("legal/page.html", page_type="terms", title="Términos y Condiciones", setting=setting)


@public_bp.get("/cookies")
def cookies():
    setting = AppSetting.get_current()
    return render_template("legal/page.html", page_type="cookies", title="Política de Cookies y Publicidad", setting=setting)


@public_bp.get("/nosotros")
def about():
    setting = AppSetting.get_current()
    return render_template("legal/page.html", page_type="about", title="Sobre Nosotros", setting=setting)


@public_bp.route("/contacto", methods=["GET", "POST"])
def contact():
    setting = AppSetting.get_current()
    target_email = (setting.contact_email or Config.CONTACT_EMAIL).strip()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        if name and email and message:
            send_email_async(
                target_email,
                f"[Contacto Web] Mensaje de {name}",
                f"<p><strong>De:</strong> {name} ({email})</p><p>{message}</p>"
            )
            flash("¡Mensaje enviado! Nuestro equipo te responderá pronto.", "success")
            return redirect(url_for("public.contact"))
        flash("Por favor completa todos los campos.", "error")
    return render_template("legal/page.html", page_type="contact", title="Contacto y Soporte", setting=setting, contact_email=target_email)


@public_bp.get("/ads.txt")
def ads_txt():
    setting = AppSetting.get_current()
    raw_id = (setting.adsense_client_id or Config.ADSENSE_CLIENT_ID or "").strip()
    pub_id = raw_id.replace("ca-", "").strip()
    lines = []
    if pub_id:
        lines.append(f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0")
    else:
        lines.append("# Configura tu ID de editor (ca-pub-...) en el Panel Admin -> Monetizacion & AdSense")
    if setting.ads_txt_extra:
        lines.append(setting.ads_txt_extra.strip())
    return Response("\n".join(lines) + "\n", mimetype="text/plain")