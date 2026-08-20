"""
Student Course Registration System
Flask application entry point.

Run with:
    python app.py
"""

from flask import Flask, render_template, session
from config import Config

from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.student import student_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)

    @app.context_processor
    def inject_session_info():
        return {
            "current_username": session.get("username"),
            "current_role": session.get("role"),
        }

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=Config.DEBUG)
