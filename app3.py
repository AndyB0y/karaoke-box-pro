import threading
from flask import Flask
from config import Config
from extensions import db, login_manager, oauth
from models import User
from seed import seed_database
from services.video_engine import ensure_font, cleanup_worker
from routes.public import public_bp
from routes.admin import admin_bp
from routes.auth import auth_bp, register_oauth


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    oauth.init_app(app)
    register_oauth(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_globals():
        return {
            "site_name": Config.SITE_NAME,
            "contact_email": Config.CONTACT_EMAIL,
            "adsense_client_id": Config.ADSENSE_CLIENT_ID,
            "google_oauth_enabled": bool(Config.GOOGLE_CLIENT_ID and Config.GOOGLE_CLIENT_SECRET),
        }

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)

    with app.app_context():
        ensure_font()
        seed_database()

    return app


app = create_app()

if __name__ == "__main__":
    threading.Thread(target=cleanup_worker, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)