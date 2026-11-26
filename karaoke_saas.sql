-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 25-11-2026 a las 02:25:24
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `karaoke_saas`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `app_settings`
--

CREATE TABLE `app_settings` (
  `id` int(11) NOT NULL,
  `guest_max_videos` int(11) NOT NULL,
  `guest_max_seconds` int(11) NOT NULL DEFAULT 30,
  `seconds_per_ad` int(11) NOT NULL,
  `max_video_seconds` int(11) NOT NULL,
  `pro_style_extra_ads` int(11) NOT NULL,
  `google_login_bonus_credits` int(11) NOT NULL,
  `watermark_guest` tinyint(1) DEFAULT NULL,
  `watermark_logged_in` tinyint(1) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `daily_user_limit` int(11) NOT NULL DEFAULT 10,
  `max_file_mb` int(11) NOT NULL DEFAULT 150,
  `max_concurrent_jobs` int(11) NOT NULL DEFAULT 2,
  `pro_max_video_seconds` int(11) NOT NULL DEFAULT 600,
  `pro_max_file_mb` int(11) NOT NULL DEFAULT 500,
  `pro_monthly_price` decimal(10,2) NOT NULL DEFAULT 9.99,
  `ad_provider` varchar(30) NOT NULL DEFAULT 'youtube',
  `ad_duration_seconds` int(11) NOT NULL DEFAULT 15,
  `ad_youtube_url` text NOT NULL,
  `adsense_slot_id` varchar(80) NOT NULL DEFAULT '',
  `adsense_client_id` varchar(60) NOT NULL DEFAULT '',
  `adsense_auto_ads` tinyint(1) NOT NULL DEFAULT 1,
  `adsense_slot_top` varchar(60) NOT NULL DEFAULT '',
  `adsense_slot_bottom` varchar(60) NOT NULL DEFAULT '',
  `ads_txt_extra` text DEFAULT NULL,
  `google_client_id` varchar(255) NOT NULL DEFAULT '',
  `google_client_secret` varchar(255) NOT NULL DEFAULT '',
  `require_email_verification` tinyint(1) NOT NULL DEFAULT 1,
  `smtp_host` varchar(150) NOT NULL DEFAULT 'smtp.gmail.com',
  `smtp_port` int(11) NOT NULL DEFAULT 587,
  `smtp_user` varchar(191) NOT NULL DEFAULT '',
  `smtp_password` varchar(255) NOT NULL DEFAULT '',
  `smtp_from_name` varchar(120) NOT NULL DEFAULT 'Karaoke Studio',
  `contact_email` varchar(191) NOT NULL DEFAULT 'soporte@tudominio.com',
  `home_hero_badge` varchar(120) NOT NULL DEFAULT 'IA DE TRANSCRIPCIÓN & SUBTÍTULOS VIRALES',
  `home_hero_title` varchar(255) NOT NULL DEFAULT 'Subtítulos Animados Tipo Karaoke en Segundos',
  `home_hero_subtitle` text NOT NULL,
  `home_slider_videos` text NOT NULL,
  `home_steps_json` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`home_steps_json`)),
  `home_showcase_videos` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `app_settings`
--

INSERT INTO `app_settings` (`id`, `guest_max_videos`, `guest_max_seconds`, `seconds_per_ad`, `max_video_seconds`, `pro_style_extra_ads`, `google_login_bonus_credits`, `watermark_guest`, `watermark_logged_in`, `updated_at`, `daily_user_limit`, `max_file_mb`, `max_concurrent_jobs`, `pro_max_video_seconds`, `pro_max_file_mb`, `pro_monthly_price`, `ad_provider`, `ad_duration_seconds`, `ad_youtube_url`, `adsense_slot_id`, `adsense_client_id`, `adsense_auto_ads`, `adsense_slot_top`, `adsense_slot_bottom`, `ads_txt_extra`, `google_client_id`, `google_client_secret`, `require_email_verification`, `smtp_host`, `smtp_port`, `smtp_user`, `smtp_password`, `smtp_from_name`, `contact_email`, `home_hero_badge`, `home_hero_title`, `home_hero_subtitle`, `home_slider_videos`, `home_steps_json`, `home_showcase_videos`) VALUES
(1, 1, 30, 15, 180, 1, 2, 1, 0, '2026-11-24 21:44:14', 10, 150, 2, 600, 500, 9.99, 'youtube', 15, 'https://www.youtube.com/shorts/TpokR1p0owE', '', '', 1, '', '', NULL, '', '', 1, 'smtp.gmail.com', 587, '', '', 'Karaoke Studio', 'soporte@tudominio.com', 'IA DE TRANSCRIPCIÓN & SUBTÍTULOS VIRALES', 'Subtítulos Animados Tipo Karaoke en Segundos', 'Convierte tus videos en contenido viral para TikTok, Reels y Shorts con IA de precisión, estilos dinámicos personalizables y renderizado ultrarrápido.', 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', NULL, 'https://www.youtube.com/watch?v=dQw4w9WgXcQ');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `plans`
--

CREATE TABLE `plans` (
  `id` int(11) NOT NULL,
  `slug` varchar(64) NOT NULL,
  `name` varchar(100) NOT NULL,
  `billing_mode` varchar(20) NOT NULL,
  `price_usd` float DEFAULT NULL,
  `ads_required_per_video` int(11) DEFAULT NULL,
  `features` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`features`)),
  `is_active` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `plans`
--

INSERT INTO `plans` (`id`, `slug`, `name`, `billing_mode`, `price_usd`, `ads_required_per_video`, `features`, `is_active`, `created_at`) VALUES
(1, 'free_ads', 'Gratis con Anuncios', 'ads', 0, 1, '{\"max_duration_sec\": 60, \"daily_limit\": 5, \"watermark\": true, \"custom_colors\": true, \"premium_styles\": false}', 1, '2026-11-24 20:05:24'),
(2, 'pro_creator', 'Creador Pro', 'paid', 8.99, 0, '{\"max_duration_sec\": 600, \"daily_limit\": 999, \"watermark\": false, \"custom_colors\": true, \"premium_styles\": true}', 1, '2026-11-24 20:05:24');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `promo_codes`
--

CREATE TABLE `promo_codes` (
  `id` int(11) NOT NULL,
  `code` varchar(50) NOT NULL,
  `reward_type` varchar(30) NOT NULL,
  `reward_value` float DEFAULT NULL,
  `max_uses` int(11) DEFAULT NULL,
  `used_count` int(11) DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `promo_codes`
--

INSERT INTO `promo_codes` (`id`, `code`, `reward_type`, `reward_value`, `max_uses`, `used_count`, `is_active`, `created_at`) VALUES
(1, 'LANZAMIENTO10', 'ad_credits', 10, 500, 0, 1, '2026-11-24 20:05:24'),
(2, 'BIENVENIDO', 'ad_credits', 10, 500, 0, 1, '2026-11-24 20:38:07');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `style_presets`
--

CREATE TABLE `style_presets` (
  `id` int(11) NOT NULL,
  `slug` varchar(100) NOT NULL,
  `label` varchar(120) NOT NULL,
  `cat` varchar(50) NOT NULL,
  `desc` varchar(255) DEFAULT NULL,
  `config` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`config`)),
  `is_premium` tinyint(1) DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `style_presets`
--

INSERT INTO `style_presets` (`id`, `slug`, `label`, `cat`, `desc`, `config`, `is_premium`, `is_active`, `created_at`) VALUES
(1, 'slide_box_yellow', 'Deslizante Amarillo Solar', 'sliding', 'Cápsula amarillo solar que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#FFD400\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(2, 'slide_box_cyan', 'Deslizante Cyan Eléctrico', 'sliding', 'Cápsula cyan eléctrico que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#00E5FF\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(3, 'slide_box_purple', 'Deslizante Púrpura Real', 'sliding', 'Cápsula púrpura real que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#7C3AED\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(4, 'slide_box_coral', 'Deslizante Coral Intenso', 'sliding', 'Cápsula coral intenso que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#FF3B5C\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(5, 'slide_box_lime', 'Deslizante Verde Lima', 'sliding', 'Cápsula verde lima que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#A3E635\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(6, 'slide_box_orange', 'Deslizante Naranja Fuego', 'sliding', 'Cápsula naranja fuego que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#F97316\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(7, 'slide_box_pink', 'Deslizante Magenta Pop', 'sliding', 'Cápsula magenta pop que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#EC4899\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(8, 'slide_box_emerald', 'Deslizante Esmeralda', 'sliding', 'Cápsula esmeralda que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#10B981\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(9, 'slide_box_cobalt', 'Deslizante Azul Cobalto', 'sliding', 'Cápsula azul cobalto que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#2563EB\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(10, 'slide_box_white', 'Deslizante Blanco Puro', 'sliding', 'Cápsula blanco puro que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#FFFFFF\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#0F172A\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(11, 'slide_box_gold', 'Deslizante Oro Metálico', 'sliding', 'Cápsula oro metálico que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#FACC15\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(12, 'slide_box_crimson', 'Deslizante Rojo Alerta', 'sliding', 'Cápsula rojo alerta que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#DC2626\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(13, 'slide_box_mint', 'Deslizante Menta Fresca', 'sliding', 'Cápsula menta fresca que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#2DD4BF\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(14, 'slide_box_violet', 'Deslizante Violeta Neón', 'sliding', 'Cápsula violeta neón que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#A855F7\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(15, 'slide_box_amber', 'Deslizante Ámbar Cálido', 'sliding', 'Cápsula ámbar cálido que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#F59E0B\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(16, 'slide_box_rose', 'Deslizante Oro Rosa', 'sliding', 'Cápsula oro rosa que se desliza suavemente sobre cada palabra.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 18, \"box_pad_y\": 10, \"box_color\": \"#F472B6\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(17, 'slide_glass_dark', 'Deslizante Cristal Oscuro', 'sliding', 'Caja translúcida estilo vidrio esmerilado con movimiento continuo.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 20, \"box_pad_y\": 12, \"box_color\": \"#000000\", \"box_alpha\": \"66\", \"base\": {\"color\": \"#E2E8F0\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(18, 'slide_glass_frost', 'Deslizante Cristal Blanco', 'sliding', 'Caja translúcida estilo vidrio esmerilado con movimiento continuo.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 20, \"box_pad_y\": 12, \"box_color\": \"#FFFFFF\", \"box_alpha\": \"66\", \"base\": {\"color\": \"#E2E8F0\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(19, 'slide_glass_neon', 'Deslizante Cristal Cyan', 'sliding', 'Caja translúcida estilo vidrio esmerilado con movimiento continuo.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 20, \"box_pad_y\": 12, \"box_color\": \"#00E5FF\", \"box_alpha\": \"66\", \"base\": {\"color\": \"#E2E8F0\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(20, 'slide_glass_berry', 'Deslizante Cristal Púrpura', 'sliding', 'Caja translúcida estilo vidrio esmerilado con movimiento continuo.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"slide_box\", \"box_pad_x\": 20, \"box_pad_y\": 12, \"box_color\": \"#7C3AED\", \"box_alpha\": \"66\", \"base\": {\"color\": \"#E2E8F0\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(21, 'box_pop_yellow', 'Bloque Amarillo Solar', 'boxes', 'Fondo sólido amarillo solar por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#FFD400\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(22, 'box_pop_cyan', 'Bloque Cyan Eléctrico', 'boxes', 'Fondo sólido cyan eléctrico por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#00E5FF\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(23, 'box_pop_purple', 'Bloque Púrpura Real', 'boxes', 'Fondo sólido púrpura real por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#7C3AED\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(24, 'box_pop_coral', 'Bloque Coral Intenso', 'boxes', 'Fondo sólido coral intenso por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#FF3B5C\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(25, 'box_pop_lime', 'Bloque Verde Lima', 'boxes', 'Fondo sólido verde lima por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#A3E635\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(26, 'box_pop_orange', 'Bloque Naranja Fuego', 'boxes', 'Fondo sólido naranja fuego por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#F97316\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(27, 'box_pop_pink', 'Bloque Magenta Pop', 'boxes', 'Fondo sólido magenta pop por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#EC4899\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(28, 'box_pop_emerald', 'Bloque Esmeralda', 'boxes', 'Fondo sólido esmeralda por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#10B981\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(29, 'box_pop_cobalt', 'Bloque Azul Cobalto', 'boxes', 'Fondo sólido azul cobalto por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#2563EB\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(30, 'box_pop_white', 'Bloque Blanco Puro', 'boxes', 'Fondo sólido blanco puro por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#0F172A\", \"border\": \"#FFFFFF\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(31, 'box_pop_gold', 'Bloque Oro Metálico', 'boxes', 'Fondo sólido oro metálico por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#FACC15\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(32, 'box_pop_crimson', 'Bloque Rojo Alerta', 'boxes', 'Fondo sólido rojo alerta por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#DC2626\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(33, 'box_pop_mint', 'Bloque Menta Fresca', 'boxes', 'Fondo sólido menta fresca por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#2DD4BF\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(34, 'box_pop_violet', 'Bloque Violeta Neón', 'boxes', 'Fondo sólido violeta neón por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#A855F7\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(35, 'box_pop_amber', 'Bloque Ámbar Cálido', 'boxes', 'Fondo sólido ámbar cálido por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#F59E0B\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(36, 'box_pop_rose', 'Bloque Oro Rosa', 'boxes', 'Fondo sólido oro rosa por palabra con efecto de escala.', '{\"font_size\": 56, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#F472B6\", \"bg_type\": \"box\", \"bord\": 10, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(37, 'box_bounce_yellow', 'Rebote Amarillo Solar', 'boxes', 'Caja amarillo solar con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#FFD400\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(38, 'box_bounce_cyan', 'Rebote Cyan Eléctrico', 'boxes', 'Caja cyan eléctrico con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#00E5FF\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(39, 'box_bounce_purple', 'Rebote Púrpura Real', 'boxes', 'Caja púrpura real con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#7C3AED\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(40, 'box_bounce_coral', 'Rebote Coral Intenso', 'boxes', 'Caja coral intenso con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#FF3B5C\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(41, 'box_bounce_lime', 'Rebote Verde Lima', 'boxes', 'Caja verde lima con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#A3E635\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(42, 'box_bounce_orange', 'Rebote Naranja Fuego', 'boxes', 'Caja naranja fuego con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#F97316\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(43, 'box_bounce_pink', 'Rebote Magenta Pop', 'boxes', 'Caja magenta pop con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#EC4899\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(44, 'box_bounce_emerald', 'Rebote Esmeralda', 'boxes', 'Caja esmeralda con animación elástica de rebote.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#10B981\", \"bg_type\": \"box\", \"bord\": 12, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(45, 'neon_yellow', 'Neón Amarillo Solar', 'glow_text', 'Resplandor luminoso amarillo solar sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#FFD400\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(46, 'neon_cyan', 'Neón Cyan Eléctrico', 'glow_text', 'Resplandor luminoso cyan eléctrico sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#00E5FF\", \"border\": \"#00E5FF\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(47, 'neon_purple', 'Neón Púrpura Real', 'glow_text', 'Resplandor luminoso púrpura real sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#7C3AED\", \"border\": \"#7C3AED\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(48, 'neon_coral', 'Neón Coral Intenso', 'glow_text', 'Resplandor luminoso coral intenso sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FF3B5C\", \"border\": \"#FF3B5C\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(49, 'neon_lime', 'Neón Verde Lima', 'glow_text', 'Resplandor luminoso verde lima sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A3E635\", \"border\": \"#A3E635\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(50, 'neon_orange', 'Neón Naranja Fuego', 'glow_text', 'Resplandor luminoso naranja fuego sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F97316\", \"border\": \"#F97316\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(51, 'neon_pink', 'Neón Magenta Pop', 'glow_text', 'Resplandor luminoso magenta pop sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#EC4899\", \"border\": \"#EC4899\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(52, 'neon_emerald', 'Neón Esmeralda', 'glow_text', 'Resplandor luminoso esmeralda sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#10B981\", \"border\": \"#10B981\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(53, 'neon_cobalt', 'Neón Azul Cobalto', 'glow_text', 'Resplandor luminoso azul cobalto sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#2563EB\", \"border\": \"#2563EB\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(54, 'neon_white', 'Neón Blanco Puro', 'glow_text', 'Resplandor luminoso blanco puro sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#FFFFFF\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(55, 'neon_gold', 'Neón Oro Metálico', 'glow_text', 'Resplandor luminoso oro metálico sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FACC15\", \"border\": \"#FACC15\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(56, 'neon_crimson', 'Neón Rojo Alerta', 'glow_text', 'Resplandor luminoso rojo alerta sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#DC2626\", \"border\": \"#DC2626\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(57, 'neon_mint', 'Neón Menta Fresca', 'glow_text', 'Resplandor luminoso menta fresca sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#2DD4BF\", \"border\": \"#2DD4BF\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(58, 'neon_violet', 'Neón Violeta Neón', 'glow_text', 'Resplandor luminoso violeta neón sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A855F7\", \"border\": \"#A855F7\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(59, 'neon_amber', 'Neón Ámbar Cálido', 'glow_text', 'Resplandor luminoso ámbar cálido sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F59E0B\", \"border\": \"#F59E0B\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(60, 'neon_rose', 'Neón Oro Rosa', 'glow_text', 'Resplandor luminoso oro rosa sobre tipografía blanca.', '{\"font_size\": 60, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 2, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F472B6\", \"border\": \"#F472B6\", \"bg_type\": \"glow\", \"bord\": 4, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:05:24'),
(61, 'cinema_yellow', 'Cine Amarillo Solar', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(62, 'cinema_cyan', 'Cine Cyan Eléctrico', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#00E5FF\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(63, 'cinema_purple', 'Cine Púrpura Real', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#7C3AED\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(64, 'cinema_coral', 'Cine Coral Intenso', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FF3B5C\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(65, 'cinema_lime', 'Cine Verde Lima', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A3E635\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(66, 'cinema_orange', 'Cine Naranja Fuego', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F97316\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(67, 'cinema_pink', 'Cine Magenta Pop', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#EC4899\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(68, 'cinema_emerald', 'Cine Esmeralda', 'glow_text', 'Estilo limpio sin bordes con sombra dura y acento de color.', '{\"font_size\": 54, \"bottom_marg\": 260, \"layout\": \"line\", \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\"}, \"active\": {\"color\": \"#10B981\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(69, 'underline_yellow', 'Barra Amarillo Solar', 'dynamic', 'Subrayado amarillo solar que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#FFD400\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(70, 'underline_cyan', 'Barra Cyan Eléctrico', 'dynamic', 'Subrayado cyan eléctrico que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#00E5FF\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#00E5FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:05:24'),
(71, 'underline_purple', 'Barra Púrpura Real', 'dynamic', 'Subrayado púrpura real que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#7C3AED\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#7C3AED\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(72, 'underline_coral', 'Barra Coral Intenso', 'dynamic', 'Subrayado coral intenso que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#FF3B5C\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FF3B5C\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(73, 'underline_lime', 'Barra Verde Lima', 'dynamic', 'Subrayado verde lima que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#A3E635\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A3E635\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(74, 'underline_orange', 'Barra Naranja Fuego', 'dynamic', 'Subrayado naranja fuego que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#F97316\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F97316\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(75, 'underline_pink', 'Barra Magenta Pop', 'dynamic', 'Subrayado magenta pop que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#EC4899\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#EC4899\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(76, 'underline_emerald', 'Barra Esmeralda', 'dynamic', 'Subrayado esmeralda que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#10B981\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#10B981\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(77, 'underline_cobalt', 'Barra Azul Cobalto', 'dynamic', 'Subrayado azul cobalto que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#2563EB\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#2563EB\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(78, 'underline_white', 'Barra Blanco Puro', 'dynamic', 'Subrayado blanco puro que viaja debajo de cada palabra.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"slide_underline\", \"box_pad_x\": 6, \"box_pad_y\": 8, \"box_color\": \"#FFFFFF\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:05:24'),
(79, 'single_yellow', 'Gigante Amarillo Solar', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 0, 1, '2026-11-24 20:05:24'),
(80, 'single_cyan', 'Gigante Cyan Eléctrico', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#00E5FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#00E5FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 0, 1, '2026-11-24 20:05:24'),
(81, 'single_purple', 'Gigante Púrpura Real', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#7C3AED\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#7C3AED\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(82, 'single_coral', 'Gigante Coral Intenso', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#FF3B5C\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FF3B5C\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(83, 'single_lime', 'Gigante Verde Lima', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#A3E635\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A3E635\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(84, 'single_orange', 'Gigante Naranja Fuego', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#F97316\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F97316\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(85, 'single_pink', 'Gigante Magenta Pop', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#EC4899\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#EC4899\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(86, 'single_emerald', 'Gigante Esmeralda', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#10B981\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#10B981\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(87, 'single_cobalt', 'Gigante Azul Cobalto', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#2563EB\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#2563EB\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(88, 'single_white', 'Gigante Blanco Puro', 'dynamic', 'Una sola palabra gigante centrada de máximo impacto visual.', '{\"font_size\": 88, \"bottom_marg\": 220, \"layout\": \"single\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(89, 'prog_yellow', 'Progresivo Amarillo Solar', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(90, 'prog_cyan', 'Progresivo Cyan Eléctrico', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#00E5FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(91, 'prog_purple', 'Progresivo Púrpura Real', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#7C3AED\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(92, 'prog_coral', 'Progresivo Coral Intenso', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FF3B5C\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(93, 'prog_lime', 'Progresivo Verde Lima', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A3E635\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(94, 'prog_orange', 'Progresivo Naranja Fuego', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F97316\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(95, 'prog_pink', 'Progresivo Magenta Pop', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#EC4899\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(96, 'prog_emerald', 'Progresivo Esmeralda', 'viral', 'Las palabras pronunciadas permanecen iluminadas en pantalla.', '{\"font_size\": 58, \"bottom_marg\": 260, \"layout\": \"progressive\", \"base\": {\"color\": \"#71717A\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\"}, \"active\": {\"color\": \"#10B981\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:05:24'),
(97, 'beast_yellow', 'Viral Beast Amarillo Solar', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(98, 'beast_cyan', 'Viral Beast Cyan Eléctrico', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#00E5FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(99, 'beast_purple', 'Viral Beast Púrpura Real', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#7C3AED\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24');
INSERT INTO `style_presets` (`id`, `slug`, `label`, `cat`, `desc`, `config`, `is_premium`, `is_active`, `created_at`) VALUES
(100, 'beast_coral', 'Viral Beast Coral Intenso', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#FF3B5C\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(101, 'beast_lime', 'Viral Beast Verde Lima', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#A3E635\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(102, 'beast_orange', 'Viral Beast Naranja Fuego', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#F97316\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(103, 'beast_pink', 'Viral Beast Magenta Pop', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#EC4899\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(104, 'beast_emerald', 'Viral Beast Esmeralda', 'viral', 'Tipografía pesada con contorno negro grueso estilo Shorts/Reels.', '{\"font_size\": 66, \"bottom_marg\": 250, \"layout\": \"line\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"alpha\": \"00\"}, \"active\": {\"color\": \"#10B981\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 7, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:05:24'),
(105, 'slide_box_red', 'Deslizante Rojo YouTube', 'sliding', 'Caja roja intensa estilo Shorts que sigue tu ritmo de voz', '{\"layout\": \"slide_box\", \"font_size\": 56, \"box_color\": \"#EF4444\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(106, 'slide_box_green', 'Deslizante Verde Esmeralda', 'sliding', 'Píldora verde menta de alto impacto para tutoriales y finanzas', '{\"layout\": \"slide_box\", \"font_size\": 56, \"box_color\": \"#10B981\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#000000\", \"bg_type\": \"none\", \"bord\": 0, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(107, 'slide_underline_gold', 'Subrayado Deslizante Dorado', 'sliding', 'Barra subrayada dorada que se desliza por debajo de cada palabra', '{\"layout\": \"slide_underline\", \"font_size\": 58, \"box_color\": \"#FFD400\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#D4D4D8\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:38:07'),
(108, 'slide_underline_cyan', 'Subrayado Deslizante Neón', 'sliding', 'Subrayado láser azul eléctrico con movimiento fluido continuo', '{\"layout\": \"slide_underline\", \"font_size\": 58, \"box_color\": \"#00F0FF\", \"box_alpha\": \"00\", \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#00F0FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:38:07'),
(109, 'hormozi_box', 'Hormozi Caja Clásica', 'boxes', 'Caja amarilla instantánea por palabra con texto negro en negrita', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#FFD400\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(110, 'red_pill', 'Píldora Roja Reels', 'boxes', 'Caja roja sólida que resalta al instante cada palabra clave', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#E11D48\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(111, 'cyan_box', 'Caja Cian Tech', 'boxes', 'Fondo azul cian brillante ideal para videos de tecnología e IA', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#E2E8F0\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#00E5FF\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(112, 'purple_punch', 'Caja Violeta Viral', 'boxes', 'Bloque morado intenso que destaca cada golpe de voz', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#7C3AED\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(113, 'lime_box', 'Caja Verde Lima', 'boxes', 'Fondo verde lima radioactivo con máxima visibilidad en móviles', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#84CC16\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(114, 'orange_box', 'Caja Naranja Fuego', 'boxes', 'Bloque naranja vibrante para contenido deportivo y motivacional', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#000000\", \"border\": \"#F97316\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(115, 'white_box_dark', 'Etiqueta Blanca Editorial', 'boxes', 'Caja blanca limpia con letra negra estilo documental moderno', '{\"layout\": \"line\", \"font_size\": 54, \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#09090B\", \"border\": \"#FFFFFF\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(116, 'dark_glass', 'Cristal Oscuro Elegante', 'boxes', 'Caja oscura semitransparente con texto dorado premium', '{\"layout\": \"line\", \"font_size\": 54, \"base\": {\"color\": \"#D4D4D8\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#09090B\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"33\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:38:07'),
(117, 'neon_green', 'Neón Verde Matrix', 'glow_text', 'Resplandor verde fosforescente sin fondo sobre el video', '{\"layout\": \"line\", \"font_size\": 58, \"base\": {\"color\": \"#A1A1AA\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3, \"shad\": 1, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#39FF14\", \"border\": \"#39FF14\", \"bg_type\": \"glow\", \"bord\": 6, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:38:07'),
(118, 'cyber_pink', 'Cyberpunk Magenta', 'glow_text', 'Texto rosa neón con halo luminoso ideal para clips nocturnos', '{\"layout\": \"line\", \"font_size\": 58, \"base\": {\"color\": \"#E4E4E7\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FF2A85\", \"border\": \"#FF2A85\", \"bg_type\": \"glow\", \"bord\": 6, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:38:07'),
(119, 'electric_blue', 'Láser Azul Eléctrico', 'glow_text', 'Halo azul brillante de ciencia ficción con efecto pop sutil', '{\"layout\": \"line\", \"font_size\": 58, \"base\": {\"color\": \"#CBD5E1\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#38BDF8\", \"border\": \"#0284C7\", \"bg_type\": \"glow\", \"bord\": 6, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:38:07'),
(120, 'golden_glow', 'Aura Dorada Luxury', 'glow_text', 'Brillo dorado cálido para podcasts, entrevistas y storytelling', '{\"layout\": \"line\", \"font_size\": 58, \"base\": {\"color\": \"#F4F4F5\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FACC15\", \"border\": \"#CA8A04\", \"bg_type\": \"glow\", \"bord\": 5, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"none\"}}', 1, 1, '2026-11-24 20:38:07'),
(121, 'karaoke_fill', 'Karaoke Progresivo', 'glow_text', 'Las palabras se van iluminando y quedan pintadas de dorado', '{\"layout\": \"progressive\", \"font_size\": 56, \"base\": {\"color\": \"#9CA3AF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(122, 'karaoke_mint', 'Karaoke Progresivo Menta', 'glow_text', 'Barrido progresivo en verde agua limpio y moderno', '{\"layout\": \"progressive\", \"font_size\": 56, \"base\": {\"color\": \"#94A3B8\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#2DD4BF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(123, 'netflix_clean', 'Cine Minimalista', 'glow_text', 'Subtítulo cinematográfico limpio con sombra suave y lectura cómoda', '{\"layout\": \"line\", \"font_size\": 52, \"base\": {\"color\": \"#D4D4D8\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"shad\": 3, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"shadow\", \"bord\": 0, \"shad\": 3, \"alpha\": \"00\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07'),
(124, 'pop_yellow', 'Pop Zoom Amarillo', 'dynamic', 'La palabra activa crece con rebote elástico y cambia a amarillo', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 0, 1, '2026-11-24 20:38:07'),
(125, 'pop_cyan', 'Pop Zoom Cian', 'dynamic', 'Rebote dinámico con cambio instantáneo a azul eléctrico', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#00F0FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 0, 1, '2026-11-24 20:38:07'),
(126, 'single_impact', 'Impacto Gigante (1 Palabra)', 'dynamic', 'Una sola palabra gigante en el centro con golpe de zoom', '{\"layout\": \"single\", \"font_size\": 84, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"shad\": 3, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFD400\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6, \"shad\": 3, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:38:07'),
(127, 'single_box_red', 'Bloque Único Rojo', 'dynamic', 'Palabra única dentro de un bloque rojo de máxima retención', '{\"layout\": \"single\", \"font_size\": 78, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#EF4444\", \"bg_type\": \"box\", \"bord\": 12, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:38:07'),
(128, 'single_neon_pink', 'Palabra Única Neón', 'dynamic', 'Una palabra a la vez con brillo neón rosa y rebote rápido', '{\"layout\": \"single\", \"font_size\": 84, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FF2A85\", \"border\": \"#FF2A85\", \"bg_type\": \"glow\", \"bord\": 7, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:38:07'),
(129, 'mrbeast_bold', 'Estilo Beast Ultra', 'viral', 'Contorno negro ultra grueso y texto gigante estilo retos virales', '{\"layout\": \"line\", \"font_size\": 62, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5.5, \"shad\": 3, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#22C55E\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 6.5, \"shad\": 3, \"alpha\": \"00\", \"anim\": \"bounce\"}}', 1, 1, '2026-11-24 20:38:07'),
(130, 'tiktok_contrast', 'TikTok Alto Contraste', 'viral', 'Palabras blancas con borde grueso y golpe amarillo intenso', '{\"layout\": \"line\", \"font_size\": 58, \"base\": {\"color\": \"#FFFFFF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FDE047\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 5.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"pop\"}}', 0, 1, '2026-11-24 20:38:07'),
(131, 'gamer_twitch', 'Streamer Twitch Morado', 'viral', 'Caja morada Twitch con resplandor y salto en cada palabra', '{\"layout\": \"line\", \"font_size\": 56, \"base\": {\"color\": \"#F3E8FF\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 4, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FFFFFF\", \"border\": \"#9333EA\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"00\", \"anim\": \"pop\"}}', 1, 1, '2026-11-24 20:38:07'),
(132, 'podcast_clip', 'Podcast Clip Viral', 'viral', 'Caja negra semitransparente con resaltado naranja cálido', '{\"layout\": \"line\", \"font_size\": 54, \"base\": {\"color\": \"#E5E7EB\", \"border\": \"#000000\", \"bg_type\": \"outline\", \"bord\": 3.5, \"shad\": 2, \"alpha\": \"00\", \"anim\": \"none\"}, \"active\": {\"color\": \"#FB923C\", \"border\": \"#18181B\", \"bg_type\": \"box\", \"bord\": 8, \"shad\": 0, \"alpha\": \"22\", \"anim\": \"none\"}}', 0, 1, '2026-11-24 20:38:07');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `email` varchar(191) NOT NULL,
  `name` varchar(120) DEFAULT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `google_id` varchar(191) DEFAULT NULL,
  `is_admin` tinyint(1) DEFAULT NULL,
  `plan_id` int(11) DEFAULT NULL,
  `ad_credits` int(11) DEFAULT NULL,
  `videos_today` int(11) DEFAULT NULL,
  `last_reset_date` date DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `total_videos_generated` int(11) NOT NULL DEFAULT 0,
  `is_pro` tinyint(1) NOT NULL DEFAULT 0,
  `pro_expires_at` datetime DEFAULT NULL,
  `email_verified` tinyint(1) NOT NULL DEFAULT 0,
  `verification_token` varchar(120) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `users`
--

INSERT INTO `users` (`id`, `email`, `name`, `password_hash`, `google_id`, `is_admin`, `plan_id`, `ad_credits`, `videos_today`, `last_reset_date`, `created_at`, `total_videos_generated`, `is_pro`, `pro_expires_at`, `email_verified`, `verification_token`) VALUES
(1, 'admin@karaokebox.local', 'Administrador', 'scrypt:32768:8:1$YfWEYusLH16ORFkn$8c60ed4d1c3add5a4d79f163500789a1a46001ff724b55d45c1380890e1dd30fa443d4ecb385a04031b2e49babc4b007d19c973a3f265e79d4c491f7a1a2eaf1', NULL, 1, 2, 0, 4, '2026-11-24', '2026-11-24 20:05:24', 4, 0, NULL, 1, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `user_styles`
--

CREATE TABLE `user_styles` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `label` varchar(120) NOT NULL,
  `cat` varchar(50) NOT NULL DEFAULT 'my_pro',
  `desc` varchar(255) NOT NULL DEFAULT 'Estilo personalizado PRO',
  `config` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`config`)),
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `app_settings`
--
ALTER TABLE `app_settings`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `plans`
--
ALTER TABLE `plans`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `slug` (`slug`);

--
-- Indices de la tabla `promo_codes`
--
ALTER TABLE `promo_codes`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `code` (`code`);

--
-- Indices de la tabla `style_presets`
--
ALTER TABLE `style_presets`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `slug` (`slug`);

--
-- Indices de la tabla `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD UNIQUE KEY `google_id` (`google_id`),
  ADD KEY `plan_id` (`plan_id`);

--
-- Indices de la tabla `user_styles`
--
ALTER TABLE `user_styles`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_user_styles_user` (`user_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `app_settings`
--
ALTER TABLE `app_settings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `plans`
--
ALTER TABLE `plans`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `promo_codes`
--
ALTER TABLE `promo_codes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `style_presets`
--
ALTER TABLE `style_presets`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=133;

--
-- AUTO_INCREMENT de la tabla `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `user_styles`
--
ALTER TABLE `user_styles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `users_ibfk_1` FOREIGN KEY (`plan_id`) REFERENCES `plans` (`id`);

--
-- Filtros para la tabla `user_styles`
--
ALTER TABLE `user_styles`
  ADD CONSTRAINT `fk_user_styles_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
