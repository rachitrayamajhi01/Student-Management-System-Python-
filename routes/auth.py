"""Authentication routes: login and logout for both roles."""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from mysql.connector import Error as DBError

from services.auth_service import authenticate

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
def index():
    if "user_id" in session:
        if session.get("role") == "administrator":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("student.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template("login.html")

        try:
            account = authenticate(email, password)
        except DBError:
            flash("We could not reach the database. Please try again shortly.", "danger")
            return render_template("login.html")

        if not account:
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        # Establish the session
        session.clear()
        session["user_id"] = account["user_id"]
        session["username"] = account["username"]
        session["role"] = account["role"]

        flash(f"Welcome back, {account['username']}!", "success")
        if account["role"] == "administrator":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("student.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
