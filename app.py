import os
from flask import Flask
from config import Config
from extensions import db, login_manager
from models import User, AppSetting
from routes.public import public_bp
from routes.auth import auth_bp, register_oauth
from routes.admin import admin_bp
from seed import seed_database


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config["BRANDING_UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Inicia sesión para continuar."

    register_oauth(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.context_processor
    def inject_globals():
        setting = AppSetting.get_current()
        client_id = (setting.adsense_client_id or Config.ADSENSE_CLIENT_ID or "").strip()
        active_site_name = (setting.site_name_custom or Config.SITE_NAME or "Karaoke Box Pro").strip()
        return {
            "site_name": active_site_name,
            "adsense_client_id": client_id,
            "adsense_auto_ads": bool(setting.adsense_auto_ads),
            "app_setting": setting,
            "theme": setting.theme_vars,
        }

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        seed_database()

    return app


app = create_app()

if __name__ == "__main__":
    print(f"Servidor {Config.SITE_NAME} corriendo en http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, threaded=True, debug=False)