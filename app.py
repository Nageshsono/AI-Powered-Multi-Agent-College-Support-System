from flask import Flask, redirect, url_for, session
from config import Config
from database.db import init_db
from routes.auth import auth_bp
from routes.chat import chat_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    init_db(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)

    @app.route("/")
    def home():
        if session.get("student_id"):
            return redirect(url_for("chat.dashboard"))
        return redirect(url_for("auth.login"))

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
