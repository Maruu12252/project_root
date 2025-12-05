from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from app.config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "main.login"


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    # Ініціалізація розширень
    db.init_app(app)
    login_manager.init_app(app)

    # Імпорт моделей (важливо для реєстрації таблиць)
    from app import models  # noqa

    # Створення таблиць і адміністратора
    with app.app_context():
        from app.models import User

        db.create_all()

        # Створюємо адміністратора, якщо він ще не існує
        if not User.query.filter_by(username="admin").first():
            admin = User(
                username="admin",
                full_name="Адміністратор Системи",
                role="admin"
            )
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()

    # Підключення маршрутів
    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)

    return app
