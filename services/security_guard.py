import time
import threading
from datetime import date
from collections import defaultdict, deque
from flask import request

SECURITY_LOCK = threading.Lock()

# Registro de peticiones por IP: { ip: deque([timestamps]) }
REQUEST_HISTORY = defaultdict(lambda: deque(maxlen=60))

# Contador diario de invitados por IP: { "YYYY-MM-DD": { ip: count } }
GUEST_IP_DAILY = defaultdict(lambda: defaultdict(int))

# Puntuación de anomalías por IP: { ip: score }
SUSPICION_SCORE = defaultdict(int)

# IPs bloqueadas temporalmente: { ip: unblock_timestamp }
BANNED_IPS = {}

# Registro de últimos eventos de seguridad para auditoría
SECURITY_EVENTS = deque(maxlen=100)

# Control de tiempo mínimo entre recompensas de anuncios por usuario: { user_id: last_reward_ts }
LAST_AD_REWARD_TS = {}


def get_client_ip() -> str:
    """Obtiene la IP real considerando Cloudflare, Nginx o conexión directa."""
    cf_ip = request.headers.get("CF-Connecting-IP", "").strip()
    if cf_ip:
        return cf_ip
    xff = request.headers.get("X-Forwarded-For", "").strip()
    if xff:
        return xff.split(",")[0].strip()
    return request.remote_addr or "127.0.0.1"


def log_security_event(ip: str, reason: str, severity: str = "WARN"):
    ts_str = time.strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts_str}] [{severity}] IP={ip} · {reason}"
    print(f">>> [SECURITY] {entry}")
    with SECURITY_LOCK:
        SECURITY_EVENTS.appendleft(entry)


def add_suspicion(ip: str, points: int, reason: str, ban_minutes: int = 30):
    """Suma puntos de sospecha; si llega a 10, bloquea la IP temporalmente."""
    with SECURITY_LOCK:
        SUSPICION_SCORE[ip] += points
        score = SUSPICION_SCORE[ip]
        if score >= 10:
            BANNED_IPS[ip] = time.time() + (ban_minutes * 60)
            SUSPICION_SCORE[ip] = 0
            log_security_event(ip, f"IP BLOQUEADA {ban_minutes} min por: {reason}", "BLOCK")
            return
    log_security_event(ip, f"+{points} pts ({score}/10) · {reason}", "WARN")


def is_ip_banned(ip: str) -> tuple[bool, int]:
    """Devuelve (esta_baneada, segundos_restantes)."""
    with SECURITY_LOCK:
        until = BANNED_IPS.get(ip)
        if not until:
            return False, 0
        rem = int(until - time.time())
        if rem <= 0:
            del BANNED_IPS[ip]
            return False, 0
        return True, rem


def check_rate_limit(ip: str, max_per_minute: int = 8) -> bool:
    """Devuelve True si la IP supera el máximo de peticiones por minuto."""
    now = time.time()
    with SECURITY_LOCK:
        q = REQUEST_HISTORY[ip]
        while q and (now - q[0]) > 60:
            q.popleft()
        q.append(now)
        if len(q) > max_per_minute:
            return True
    return False


def get_guest_ip_usage_today(ip: str) -> int:
    today_key = date.today().isoformat()
    with SECURITY_LOCK:
        # Limpiar días anteriores para no acumular memoria
        for k in list(GUEST_IP_DAILY.keys()):
            if k != today_key:
                del GUEST_IP_DAILY[k]
        return GUEST_IP_DAILY[today_key][ip]


def increment_guest_ip_usage_today(ip: str):
    today_key = date.today().isoformat()
    with SECURITY_LOCK:
        GUEST_IP_DAILY[today_key][ip] += 1


def validate_ad_reward_timing(user_id: int, min_seconds: int) -> tuple[bool, int]:
    """
    Verifica que haya pasado el tiempo real mínimo del anuncio antes de acreditar,
    evitando scripts que llamen a /auth/ad/reward en bucle.
    """
    now = time.time()
    # Margen de tolerancia de 1.5s por latencia de red
    required_wait = max(3.0, float(min_seconds) - 1.5)
    with SECURITY_LOCK:
        last = LAST_AD_REWARD_TS.get(user_id, 0.0)
        elapsed = now - last
        if last > 0 and elapsed < required_wait:
            return False, int(required_wait - elapsed) + 1
        LAST_AD_REWARD_TS[user_id] = now
    return True, 0