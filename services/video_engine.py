import os
import re
import shutil
import subprocess
import threading
import time
from faster_whisper import WhisperModel
from PIL import ImageFont
from services.font_manager import resolve_font

JOB_TTL_SECONDS = 7200

_model = None
_model_lock = threading.Lock()
JOBS = {}
JOBS_LOCK = threading.Lock()


def get_model():
    global _model
    with _model_lock:
        if _model is None:
            print(">>> [INFO] Cargando modelo Whisper (small / int8)…")
            _model = WhisperModel("small", device="cpu", compute_type="int8")
    return _model


def ensure_font(font_id: str = "dejavu") -> dict:
    return resolve_font(font_id)


def cleanup_worker():
    while True:
        time.sleep(900)
        now = time.time()
        expired = []
        with JOBS_LOCK:
            for jid, job in list(JOBS.items()):
                if now - job.get("created_at", now) > JOB_TTL_SECONDS:
                    expired.append((jid, job.get("tmp")))
                    del JOBS[jid]
        for jid, tmp_dir in expired:
            if tmp_dir and os.path.exists(tmp_dir):
                shutil.rmtree(tmp_dir, ignore_errors=True)


def hex_to_ass(hex_str: str, alpha: str = "00") -> str:
    hex_str = hex_str.lstrip("#").upper()
    if len(hex_str) != 6:
        hex_str = "FFD400"
    r, g, b = hex_str[0:2], hex_str[2:4], hex_str[4:6]
    return f"&H{alpha}{b}{g}{r}"


def contrast_text_color(hex_str: str) -> str:
    hex_str = hex_str.lstrip("#")
    if len(hex_str) != 6:
        return "#000000"
    r, g, b = int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return "#000000" if lum > 0.58 else "#FFFFFF"


def ffprobe_size(path: str):
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "csv=p=0", path,
        ]
    ).decode().strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def ffprobe_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        path,
    ]).decode().strip()
    try:
        return max(1.0, float(out))
    except ValueError:
        return 10.0


def fmt_time(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_escape(s: str) -> str:
    return s.replace("\\", "/").replace("{", "(").replace("}", ")")


def format_word_text(text: str, uppercase: bool = False, strip_punct: bool = False) -> str:
    if strip_punct:
        text = re.sub(r"[.,;:¿?¡!\"'()\[\]—–-]", "", text).strip()
    if uppercase:
        text = text.upper()
    return text


def group_lines(words, max_words=3, max_gap=0.58, max_chars=18):
    lines, cur = [], []
    for w in words:
        if cur and (
            w["start"] - cur[-1]["end"] > max_gap
            or len(cur) >= max_words
            or sum(len(x["word"]) for x in cur) + len(cur) > max_chars
        ):
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def ass_rounded_rect_positive(w: float, h: float, r: float = 12.0) -> str:
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    c = r * 0.55228475
    return (
        f"m {r:.1f} 0.0 l {w - r:.1f} 0.0 "
        f"b {w - r + c:.1f} 0.0 {w:.1f} {r - c:.1f} {w:.1f} {r:.1f} "
        f"l {w:.1f} {h - r:.1f} "
        f"b {w:.1f} {h - r + c:.1f} {w - r + c:.1f} {h:.1f} {w - r:.1f} {h:.1f} "
        f"l {r:.1f} {h:.1f} "
        f"b {r - c:.1f} {h:.1f} 0.0 {h - r + c:.1f} 0.0 {h - r:.1f} "
        f"l 0.0 {r:.1f} "
        f"b 0.0 {r - c:.1f} {r - c:.1f} 0.0 {r:.1f} 0.0"
    )


def build_ass(lines, video_w, video_h, preset, custom=None, font_meta=None):
    custom = custom or {}
    font_meta = font_meta or resolve_font(custom.get("font_id") or preset.get("font_id") or "dejavu")
    font_family = font_meta["family"]
    font_path = font_meta["path"]

    is_vertical = video_h > video_w
    aspect_factor = 0.84 if is_vertical else 1.0
    size_mult = float(custom.get("size_pct", 100)) / 100.0
    fs = max(24, int(preset["font_size"] * aspect_factor * size_mult))

    layout = preset["layout"]
    y_pct = custom.get("y_pct")
    bm = int(video_h * (float(y_pct) / 100.0)) if y_pct is not None else int(video_h * 0.24)

    base_font = ImageFont.truetype(font_path, fs)
    base_tw = base_font.getlength
    base_ascent, base_descent = base_font.getmetrics()
    base_glyph_h = base_ascent + base_descent

    active_bord = preset["active"].get("bord", 0)
    if layout in ("slide_box", "slide_underline"):
        base_word_gap = max(16, int(fs * 0.32))
    elif preset["active"]["bg_type"] == "box":
        base_word_gap = (active_bord * 2) + max(12, int(fs * 0.18))
    else:
        base_word_gap = max(12, int(fs * 0.26))

    # Ancho seguro del lienzo (88% del ancho del video) para evitar desbordes laterales
    max_safe_w = video_w * 0.88
    margin_lr = max(24, int(video_w * 0.06))

    custom_accent = custom.get("accent_color", "").strip()
    if custom_accent and not custom_accent.startswith("#"):
        custom_accent = ""

    b_color = hex_to_ass(preset["base"]["color"], preset["base"].get("alpha", "00"))
    b_bord = hex_to_ass(preset["base"]["border"], preset["base"].get("alpha", "00"))
    b_bord_size = preset["base"].get("bord", 0)
    b_style = 3 if preset["base"]["bg_type"] == "box" else 1
    b_shadow = 3 if preset["base"]["bg_type"] == "shadow" else 0

    raw_a_color = preset["active"]["color"]
    raw_a_border = preset["active"]["border"]
    raw_box_color = preset.get("box_color", "#FFD400")

    if custom_accent:
        if layout in ("slide_box", "slide_underline"):
            raw_box_color = custom_accent
            raw_a_color = contrast_text_color(custom_accent) if layout == "slide_box" else custom_accent
        elif preset["active"]["bg_type"] == "box":
            raw_a_border = custom_accent
            raw_a_color = contrast_text_color(custom_accent)
        elif preset["active"]["bg_type"] == "glow":
            raw_a_color = custom_accent
            raw_a_border = custom_accent
        else:
            raw_a_color = custom_accent

    a_color = hex_to_ass(raw_a_color, preset["active"].get("alpha", "00"))
    a_bord = hex_to_ass(raw_a_border, preset["active"].get("alpha", "00"))
    a_bord_size = preset["active"].get("bord", 0)
    a_style = 3 if preset["active"]["bg_type"] == "box" else 1
    a_shadow = 3 if preset["active"]["bg_type"] == "shadow" else 0

    box_color = hex_to_ass(raw_box_color, "00")
    box_alpha = preset.get("box_alpha", "00")

    anim = preset["active"].get("anim", "none")
    anim_tag = ""
    if anim == "pop":
        anim_tag = r"\t(0,90,\fscx115\fscy115)\t(90,190,\fscx100\fscy100)"
    elif anim == "bounce":
        anim_tag = r"\t(0,90,\fscx118\fscy118)\t(90,180,\fscx92\fscy92)\t(180,260,\fscx100\fscy100)"
    elif anim == "fade":
        anim_tag = r"\fad(80,80)"

    if preset["active"]["bg_type"] == "glow":
        anim_tag += r"\blur10"

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {video_w}
PlayResY: {video_h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,{font_family},{fs},{b_color},&H000000FF,{b_bord},&H64000000,-1,0,0,0,100,100,0,0,{b_style},{b_bord_size},{b_shadow},5,{margin_lr},{margin_lr},0,1
Style: Active,{font_family},{fs},{a_color},&H000000FF,{a_bord},&H64000000,-1,0,0,0,100,100,0,0,{a_style},{a_bord_size},{a_shadow},5,{margin_lr},{margin_lr},0,1
Style: SlideBox,{font_family},{fs},{box_color},&H000000FF,{box_color},&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for line in lines:
        if not line:
            continue
        ls, le = line[0]["start"], line[-1]["end"]

        if layout == "single":
            for w in line:
                x = video_w / 2.0
                y = video_h - bm - (fs / 2.0)
                text = ass_escape(w["word"])
                raw_w = base_tw(w["word"]) + (active_bord * 2)
                single_fit = ""
                if raw_w > max_safe_w and raw_w > 0:
                    fit_fs = max(20, int(fs * (max_safe_w / raw_w)))
                    single_fit = f"\\fs{fit_fs}"
                events.append(
                    f"Dialogue: 1,{fmt_time(w['start'])},{fmt_time(w['end'])},Active,,0,0,0,,{{\\an5\\pos({x:.1f},{y:.1f}){single_fit}{anim_tag}}}{text}"
                )
            continue

        # Calcular ancho total real incluyendo rellenos laterales de cajas/bordes
        base_pad_x = int(preset.get("box_pad_x", 16) * size_mult)
        extra_outer = (base_pad_x * 2) if layout in ("slide_box", "slide_underline") else (active_bord * 2)
        raw_total_w = sum(base_tw(w["word"]) for w in line) + (base_word_gap * (len(line) - 1)) + extra_outer

        # Si el bloque completo excede el 88% del ancho del video, escalamos fuente y espaciados
        if raw_total_w > max_safe_w and raw_total_w > 0:
            line_scale = max(0.45, max_safe_w / raw_total_w)
            line_fs = max(20, int(fs * line_scale))
            line_font = ImageFont.truetype(font_path, line_fs)
            tw = line_font.getlength
            asc, desc = line_font.getmetrics()
            glyph_visual_h = asc + desc
            word_gap = max(8, int(base_word_gap * line_scale))
            fs_tag = f"\\fs{line_fs}"
        else:
            line_scale = 1.0
            line_fs = fs
            tw = base_tw
            glyph_visual_h = base_glyph_h
            word_gap = base_word_gap
            fs_tag = ""

        center_y = video_h - bm - (line_fs / 2.0)
        total_w = sum(tw(w["word"]) for w in line) + (word_gap * (len(line) - 1))
        cx = (video_w - total_w) / 2.0

        word_items = []
        for idx, w in enumerate(line):
            ww = tw(w["word"])
            word_cx = cx + (ww / 2.0)
            seg_start = w["start"]
            if layout in ("slide_box", "slide_underline"):
                seg_end = line[idx + 1]["start"] if idx + 1 < len(line) else le
                if seg_end <= seg_start:
                    seg_end = w["end"]
            else:
                seg_end = w["end"]

            word_items.append({
                "word": w["word"], "start": seg_start, "end": seg_end,
                "ww": ww, "cx": word_cx, "cy": center_y,
            })
            cx += ww + word_gap

        if layout in ("slide_box", "slide_underline"):
            pad_x = max(6, int(preset.get("box_pad_x", 16) * size_mult * line_scale))
            pad_y = max(4, int(preset.get("box_pad_y", 8) * size_mult * line_scale))
            is_underline = layout == "slide_underline"
            corner_r = 4.0 if is_underline else max(8.0, 12.0 * size_mult * line_scale)
            visual_center_y = center_y + (line_fs * 0.04)

            for idx, item in enumerate(word_items):
                box_w = item["ww"] + (pad_x * 2)
                box_h = max(5.0, 8.0 * size_mult * line_scale) if is_underline else (glyph_visual_h + pad_y * 2)

                target_left = max(4.0, item["cx"] - (box_w / 2.0))
                if is_underline:
                    target_top = visual_center_y + (glyph_visual_h / 2.0) + (pad_y * 0.5)
                else:
                    target_top = visual_center_y - (box_h / 2.0)

                if idx == 0:
                    prev_left, prev_top = target_left, target_top
                else:
                    prev = word_items[idx - 1]
                    prev_box_w = prev["ww"] + (pad_x * 2)
                    prev_left = max(4.0, prev["cx"] - (prev_box_w / 2.0))
                    prev_top = target_top

                dur_ms = max(1, int((item["end"] - item["start"]) * 1000))
                slide_ms = min(130, dur_ms)

                rect_shape = ass_rounded_rect_positive(box_w, box_h, r=corner_r)
                move_tag = f"\\move({prev_left:.1f},{prev_top:.1f},{target_left:.1f},{target_top:.1f},0,{slide_ms})"
                alpha_tag = f"\\1a&H{box_alpha}&"

                events.append(
                    f"Dialogue: 0,{fmt_time(item['start'])},{fmt_time(item['end'])},SlideBox,,0,0,0,,"
                    f"{{\\an7{move_tag}{alpha_tag}\\p1}}{rect_shape}{{\\p0}}"
                )

        for item in word_items:
            text = ass_escape(item["word"])
            pos_tag = f"\\an5\\pos({item['cx']:.1f},{item['cy']:.1f}){fs_tag}"

            if item["start"] > ls:
                events.append(
                    f"Dialogue: 1,{fmt_time(ls)},{fmt_time(item['start'])},Base,,0,0,0,,{{{pos_tag}}}{text}"
                )
            events.append(
                f"Dialogue: 2,{fmt_time(item['start'])},{fmt_time(item['end'])},Active,,0,0,0,,{{{pos_tag}{anim_tag}}}{text}"
            )
            if item["end"] < le:
                style_after = "Active" if layout == "progressive" else "Base"
                events.append(
                    f"Dialogue: 1,{fmt_time(item['end'])},{fmt_time(le)},{style_after},,0,0,0,,{{{pos_tag}}}{text}"
                )

    return header + "\n".join(events) + "\n"