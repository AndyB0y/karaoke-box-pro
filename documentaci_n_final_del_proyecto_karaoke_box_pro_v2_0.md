# DOCUMENTO MAESTRO DE ARQUITECTURA, FUNCIONAMIENTO Y DESPLIEGUE · KARAOKE BOX PRO (VERSIÓN 2.0 FINAL)

> **Propósito de este documento:** Referencia integral (nivel funcional/usuario y nivel técnico/ingeniería) de la plataforma SaaS **Karaoke Box Pro**. Contiene la arquitectura modular en Flask, esquema completo de base de datos, métodos del motor de transcripción y renderizado vectorial (con auto-ajuste anti-desbordamiento), sistema de colas prioritarias, seguridad anti-evasión, panel administrativo de 8 pestañas (con 3 temas globales, identidad de marca y módulo SEO completo) y especificaciones de infraestructura en la nube.

---

## PARTE I · NIVEL FUNCIONAL Y DE USUARIO

### 1. ¿Qué es Karaoke Box Pro?
**Karaoke Box Pro** es una aplicación web SaaS diseñada para creadores de contenido (TikTok, Instagram Reels, YouTube Shorts, podcasts y agencias audiovisuales) que permite **transcribir audio con IA y quemar subtítulos animados de alta retención** directamente sobre sus videos desde el navegador, sin instalar editores externos.

### 2. Flujo de Experiencia de Usuario (End-to-End)
1. **Portada Comercial Configurable (`/`):**
   * Presenta la propuesta de valor mediante un **Hero dinámico** (insignia, título H1, subtítulo y un **slider interactivo** de videos de demostración en YouTube o MP4 directo).
   * Explica el proceso en **4 pasos visuales** (*"¿Cómo Funciona?"*) y muestra una **galería de resultados reales** generados por usuarios.
2. **Estudio Interactivo de Subtítulos (`/estudio`):**
   * **Carga inteligente:** Admite arrastrar y soltar (`drag & drop`) o seleccionar archivos `MP4`, `MOV` o `WebM`, detectando automáticamente la orientación (`16:9` horizontal o `9:16` vertical) y calculando en tiempo real el costo en créditos/anuncios según la duración.
   * **Vista Previa en Tiempo Real (Live Preview):** Superpone una simulación animada en vivo sobre el reproductor local para probar estilos, tipografías, colores de acento, posición vertical (`Y%`) y tamaño de texto (`65%`–`145%`), con **auto-ajuste proporcional** para evitar desbordes fuera del marco del video.
   * **Catálogo Categorizado:** Plantillas organizadas en *Caja Deslizante*, *Caja por Palabra*, *Neón & Texto*, *Impacto / Single*, *Virales & Gaming* y *Mis Estilos PRO*.
   * **Creador de Estilos PRO:** Permite a usuarios VIP diseñar, previsualizar y guardar hasta **12 plantillas personalizadas** con fuentes exclusivas (`Anton`, `Bangers`, `Montserrat`, `Oswald`, `Poppins`, `DejaVu Sans`).
   * **Renderizado con Progreso en Vivo (SSE):** Una ventana modal transmite en tiempo real el estado de la cola, las palabras transcritas conforme las detecta la IA y el porcentaje de quemado de video mediante **Server-Sent Events**, permitiendo cancelar en cualquier instante.
3. **Cuentas, Créditos y Cupones (`/auth/login` y `/auth/profile`):**
   * Registro e inicio de sesión manual o mediante **Google OAuth 2.0** (con verificación de correo SMTP opcional y bono de créditos de bienvenida).
   * Perfil de usuario con consulta de saldo de créditos, historial diario/total, vigencia del Plan PRO y **canje de códigos promocionales**.

### 3. Modelo Freemium de 3 Niveles de Acceso

| Característica | Nivel 1 · Invitado (Sin Registro) | Nivel 2 · Registrado Gratuito | Nivel 3 · Plan PRO (VIP / Admin) |
| :--- | :--- | :--- | :--- |
| **Acceso** | Inmediato sin cuenta | Registro manual o Google OAuth | Suscripción / Cupón PRO / Admin |
| **Límite diario** | Configurable (`guest_max_videos`, ej. 1/día) | Configurable (`daily_user_limit`, ej. 10/día) | **Ilimitado** |
| **Duración máxima** | Corta (`guest_max_seconds`, ej. 30s) | Media (`max_video_seconds`, ej. 180s) | Extendida (`pro_max_video_seconds`, ej. 600s) |
| **Peso máximo archivo** | `max_file_mb` (ej. 150 MB) | `max_file_mb` (ej. 150 MB) | `pro_max_file_mb` (ej. 500 MB) |
| **Costo por video** | Gratis dentro de su cuota diaria | 1 crédito cada `seconds_per_ad` seg (+ extra en estilos PRO) | **0 créditos (Sin anuncios)** |
| **Cola de renderizado** | Cola estándar (`STANDARD_QUEUE`, 2 hilos FFmpeg) | Cola estándar (`STANDARD_QUEUE`, 2 hilos FFmpeg) | **Cola Prioritaria VIP (`PRIORITY_QUEUE`, 4 hilos FFmpeg)** |
| **Tipografías y Creador** | Fuente base (`DejaVuSans-Bold`) | Fuente base (`DejaVuSans-Bold`) | Todas las fuentes + **Creador de 12 estilos** |
| **Marca de agua** | Configurable (`watermark_guest`) | Configurable (`watermark_logged_in`) | **Nunca lleva marca de agua** |
| **Publicidad en interfaz** | Activa (AdSense / Banners) | Activa + Modal recompensado si faltan créditos | **100% libre de publicidad** |

---

## PARTE II · ARQUITECTURA TÉCNICA, LENGUAJES Y STACK

### 1. Stack Tecnológico y Librerías
* **Lenguaje Backend:** **Python 3.13**
* **Framework Web y Seguridad:** **Flask** (Blueprints modulares), **Flask-SQLAlchemy** (ORM), **Flask-Login** (gestión de sesiones), **Werkzeug** (`generate_password_hash`, `check_password_hash`, `secure_filename`).
* **Base de Datos:** **MySQL / MariaDB** (`mysql+pymysql` con codificación `utf8mb4`, `pool_pre_ping=True`, `pool_recycle=280`).
* **Inteligencia Artificial, Tipografía y Multimedia:**
  * **`faster-whisper`:** Modelo neuronal `small` (`device="cpu"`, `compute_type="int8"`) compartido en memoria como singleton thread-safe para transcripción con marcas de tiempo por palabra.
  * **`FFmpeg` & `FFprobe`:** Subprocesos nativos para extracción de audio PCM 16kHz mono, lectura de metadatos (`width`, `height`, `duration`) y quemado de subtítulos vectoriales en H.264.
  * **`Pillow` (`PIL.ImageFont`):** Medición exacta en píxeles de glifos (`getlength`, `getmetrics`) para calcular cajas deslizantes y escalado automático anti-desbordamiento.
* **Frontend:** **HTML5**, **Jinja2** (plantillas heredadas + `@app.context_processor`), **CSS3** (Variables CSS dinámicas en `:root`, Grid, Flexbox, `aspect-ratio`), **Vanilla JavaScript (ES6+)**, **FontAwesome 6.5.2**, **Google Fonts** y **EventSource API (SSE)**.
* **Integraciones Externas:** Google OAuth 2.0, Google AdSense (Auto Ads, slots dedicados y `/ads.txt` dinámico), YouTube Embed API (pool rotativo) y correo **SMTP STARTTLS**.

### 2. Estructura de Directorios y Archivos

```text
E:\karaoke_saas\
├── app.py                        # Fábrica create_app(), creación de BRANDING_UPLOAD_FOLDER, Blueprints y context_processor global
├── config.py                     # Clase Config: DB URI, BRANDING_UPLOAD_FOLDER, límites de subida, SMTP, OAuth y AdSense
├── extensions.py                 # Instancias desacopladas: db = SQLAlchemy(), login_manager = LoginManager()
├── models.py                     # Modelos ORM (AppSetting, User, StylePreset, UserStyle, PromoCode), SITE_THEMES y DEFAULT_HOME_STEPS
├── seed.py                       # Inicialización idempotente de tablas, configuración base, admin por defecto y catálogo inicial de estilos
├── static/
│   └── uploads/
│       └── branding/             # Almacenamiento persistente de Logo rectangular, Favicon y Miniatura OpenGraph (1200x630)
├── routes/
│   ├── public.py                 # Blueprint 'public': /, /estudio, /planes, /start, /stream/<id>, /status/<id>, /cancel/<id>, /download*, /pro/styles/*, /ads.txt, legales
│   ├── auth.py                   # Blueprint 'auth' (/auth): login manual, Google OAuth, verificación SMTP, perfil, /ad/reward, /promo/redeem
│   └── admin.py                  # Blueprint 'admin' (/admin): dashboard de 8 pestañas y endpoints POST de gestión
├── services/
│   ├── video_engine.py           # JOBS, JOBS_LOCK, get_model(), ffprobe_size/duration(), group_lines(), ass_rounded_rect_positive(), build_ass() con auto-escalado
│   ├── font_manager.py           # Catálogo AVAILABLE_FONTS y resolución de rutas TTF/OTF con resolve_font()
│   ├── mailer.py                 # Envío síncrono (send_email_sync) y en hilo (send_email_async) vía smtplib STARTTLS
│   └── security_guard.py         # Protección anti-abuso: get_client_ip(), rate limiting, baneo temporal y cuota diaria por IP para invitados
└── templates/
    ├── base.html                 # Layout maestro: motor de 3 temas CSS, logo dinámico, meta tags SEO/OpenGraph/Twitter, navbar y footer
    ├── home.html                 # Portada comercial con Hero Slider, pasos "¿Cómo Funciona?" y galería de resultados
    ├── index.html                # Estudio interactivo con vista previa en vivo auto-escalable, creador PRO, modal de anuncios y progreso SSE
    ├── pricing.html              # Comparativa pública de planes y precios
    ├── auth/
    │   ├── login.html            # Acceso manual + botón Google OAuth + reenvío de activación
    │   └── profile.html          # Perfil de usuario, créditos, estado PRO y canje de cupones
    ├── admin/
    │   └── dashboard.html        # Panel administrativo con 8 pestañas y simulador visual en vivo de Google/Redes Sociales
    └── legal/
        └── page.html             # Plantilla unificada para /privacidad, /terminos, /cookies, /nosotros y /contacto
```

---

## PARTE III · ESQUEMA DE BASE DE DATOS Y MODELOS (`models.py`)

### 1. `app_settings` (`AppSetting` — Registro Singleton `id=1`)
Centraliza toda la configuración operativa, visual y SEO modificable en caliente desde `/admin`:

* **Cuotas y Capacidad del Servidor:**
  * `guest_max_videos`, `guest_max_seconds`, `seconds_per_ad`, `max_video_seconds`, `daily_user_limit`, `max_file_mb`, `pro_style_extra_ads`, `google_login_bonus_credits`, `pro_max_video_seconds`, `pro_max_file_mb`, `pro_monthly_price`, `max_concurrent_jobs`, `watermark_guest`, `watermark_logged_in`.
* **Identidad Visual y Sistema de 3 Temas (`SITE_THEMES`):**
  * `site_theme` (`VARCHAR(40)`):
    * `'studio_dark'` (*Obsidian & Gold*): Carbón profundo `#0d0d12` + amarillo solar `#FFD400`.
    * `'editorial_light'` (*Swiss Studio Claro*): Blanco hueso `#f5f5f2` + tarjetas `#ffffff` + azul cobalto `#2563eb`.
    * `'cinema_slate'` (*Cinema Slate*): Gris pizarra cinematográfico `#15171c` + naranja coral `#ff5a36`.
  * `site_name_custom`, `logo_url` (`240x60 px`), `favicon_url` (`64x64` / `180x180 px`), `og_image_url` (`1200x630 px`).
* **Módulo SEO Completo:**
  * `seo_title`, `seo_description`, `seo_keywords`, `seo_robots`, `seo_canonical_url`, `google_site_verification`, `seo_head_extra` (Scripts, Google Analytics, Meta Pixel o JSON-LD Schema.org).
* **Home, Contacto, Publicidad y Autenticación:**
  * `contact_email`, `home_hero_badge`, `home_hero_title`, `home_hero_subtitle`, `home_slider_videos`, `home_steps_json`, `home_showcase_videos`.
  * `ad_provider` (`'youtube'` | `'adsense'` | `'demo'`), `ad_duration_seconds`, `ad_youtube_url`, `adsense_client_id`, `adsense_auto_ads`, `adsense_slot_id`, `adsense_slot_top`, `adsense_slot_bottom`, `ads_txt_extra`.
  * `google_client_id`, `google_client_secret`, `require_email_verification`, `smtp_host`, `smtp_port`, `smtp_user`, `smtp_password`, `smtp_from_name`.

### 2. `users` (`User`), `style_presets` (`StylePreset`), `user_styles` (`UserStyle`) y `promo_codes` (`PromoCode`)
* **`User`:** `id`, `email` (UNIQUE), `name`, `password_hash`, `google_id` (UNIQUE), `email_verified`, `verification_token`, `is_admin`, `is_pro`, `pro_expires_at`, `ad_credits`, `videos_today`, `total_videos_generated`, `last_reset_date`, `created_at`. Métodos: `has_active_pro` (con expiración automática), `sync_daily_reset()`, `set_password()`, `check_password()`.
* **`StylePreset` & `UserStyle`:** Almacenan la configuración JSON (`layout`, `font_size`, `font_id`, `box_color`, `base`, `active`) y serializan mediante `to_dict()`.
* **`PromoCode`:** Gestiona cupones de tipo `ad_credits` o `pro_days` con control de `max_uses` y `used_count`.

---

## PARTE IV · MOTOR DE RENDERIZADO, COLAS Y SEGURIDAD

### 1. Métodos del Motor de Subtítulos (`services/video_engine.py`)
* `get_model()`: Carga `WhisperModel("small", device="cpu", compute_type="int8")` una sola vez en RAM protegido por `_model_lock`.
* `group_lines(words, max_words=3, max_gap=0.58, max_chars=18)`: Segmenta las palabras en líneas cortas optimizadas para lectura rápida.
* `ass_rounded_rect_positive(w, h, r)`: Genera comandos vectoriales Bézier (`\p1 ... \p0`) para dibujar píldoras redondeadas animadas con `\move(...)` en los estilos `slide_box` y `slide_underline`.
* `build_ass(lines, video_w, video_h, preset, custom, font_meta)`:
  * Calcula métricas exactas de fuente con `PIL.ImageFont`.
  * **Protección Anti-Desbordamiento (Auto-Escalado Dinámico):** Define un ancho seguro `max_safe_w = video_w * 0.88` y márgenes laterales `margin_lr = max(24, int(video_w * 0.06))`. Si el ancho acumulado de una línea (incluyendo espaciado entre palabras y rellenos de caja) o de una palabra gigante en modo `single` supera el `88%` de `video_w`, calcula automáticamente un factor `line_scale` para reducir proporcionalmente la fuente (`\fs`), el espacio entre palabras (`word_gap`) y el padding de la caja deslizante (`pad_x`, `pad_y`), garantizando que el texto nunca se salga de la pantalla.
  * Calcula contraste automático de color de texto (`contrast_text_color`) cuando el usuario elige un color de acento personalizado.
* `cleanup_worker()`: Hilo daemon que limpia cada 15 minutos los directorios temporales con antigüedad mayor a `JOB_TTL_SECONDS` (`7200s`).

### 2. Gestión de Concurrencia (`CPU Guard`) y Seguridad
* **Doble Cola Prioritaria:** `PRIORITY_QUEUE` (usuarios PRO/Admin, FFmpeg con `-threads 4`) y `STANDARD_QUEUE` (invitados/gratuitos, FFmpeg con `-threads 2`), limitadas por `AppSetting.max_concurrent_jobs` y tope de espera `MAX_QUEUE_WAITING = 15`.
* **Triple Barrera Anti-Evasión (`services/security_guard.py`):** Valida `max(session, cookie, ip_usage)` para cuotas diarias de invitados, junto con rate limiting y baneo temporal por IP sospechosa.

---

## PARTE V · INVENTARIO DE RUTAS Y PANEL ADMINISTRATIVO

* **Blueprint `public` (`routes/public.py`):** `/`, `/estudio`, `/planes`, `/start`, `/stream/<job_id>`, `/status/<job_id>`, `/cancel/<job_id>`, `/download/<job_id>`, `/download_attachment/<job_id>`, `/pro/styles/save`, `/pro/styles/delete/<id>`, `/ads.txt`, `/privacidad`, `/terminos`, `/cookies`, `/nosotros`, `/contacto`.
* **Blueprint `auth` (`routes/auth.py`, `/auth`):** `/login`, `/google`, `/google/callback`, `/verify/<token>`, `/resend-verification`, `/profile`, `/logout`, `/ad/reward`, `/promo/redeem`.
* **Blueprint `admin` (`routes/admin.py`, `/admin` — 8 Pestañas):**
  1. `#branding` (**Apariencia, Marca & SEO**): 3 temas globales, subida de Logo rectangular, Favicon y Miniatura OpenGraph `1200x630`, simulador en vivo de Google Search y tarjetas sociales, y editor SEO completo.
  2. `#home` (**Home & Contacto**): Correo oficial, Hero, pasos *"¿Cómo Funciona?"*, slider de videos y galería.
  3. `#settings` (**Planes, Límites & Servidor**): Cuotas de los 3 niveles, precio PRO, renders simultáneos (`max_concurrent_jobs`) y marcas de agua.
  4. `#auth` (**Google Login & Correo**): Credenciales OAuth 2.0, SMTP y prueba de envío.
  5. `#ads` (**Monetización & AdSense**): Proveedor de anuncios, pool de YouTube y slots AdSense.
  6. `#styles` (**Estilos**): Gestión del catálogo `StylePreset`.
  7. `#promos` (**Promos**): Gestión de cupones `PromoCode`.
  8. `#users` (**Usuarios**): Alta manual, activación de cuentas, concesión de días PRO y créditos.

---

## PARTE VI · REQUISITOS DE INFRAESTRUCTURA Y DESPLIEGUE EN PRODUCCIÓN

1. **Hosting Incompatible:** No desplegar en **cPanel compartido**, debido a los límites estrictos de RAM/CPU de CloudLinux, ausencia de binarios nativos `ffmpeg`/`ffprobe` y reciclaje de procesos Passenger que interrumpen conexiones SSE.
2. **Dimensionamiento Recomendado (VPS / Cloud):**
   * **Mínimo operativo:** 2 vCPU / **4 GB RAM** (configurar `max_concurrent_jobs = 1`).
   * **Recomendado para ~100 usuarios:** **4 vCPU / 8 GB RAM** (configurar `max_concurrent_jobs = 2`), como **GCP `e2-standard-2` / `e2-standard-4`**, **Oracle Cloud Ampere A1 (2+ OCPU / 12+ GB RAM Always Free)** o **Hetzner Cloud CX33 (4 vCPU / 8 GB RAM)**.
3. **Configuración Crítica de Gunicorn + Nginx + Google OAuth:**
   * Debido a que `JOBS`, `PRIORITY_QUEUE` y `STANDARD_QUEUE` residen en memoria compartida del proceso Python, ejecutar Gunicorn con **un único proceso worker y múltiples hilos**:
     ```bash
     gunicorn --workers 1 --worker-class gthread --threads 16 --timeout 300 --bind 127.0.0.1:8000 app:app
     ```
   * Configurar **Nginx** como proxy inverso con `proxy_buffering off;` (indispensable para **Server-Sent Events** en `/stream/<job_id>`), `client_max_body_size 500M;` y certificado SSL gratuito vía **Certbot (Let's Encrypt)** para habilitar el callback `https://tudominio.com/auth/google/callback` en **Google Cloud OAuth 2.0**.