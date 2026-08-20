"""Reusable decorators for protecting routes by login state and role."""

from functools import wraps
from flask import session, redirect, url_for, flash, abort


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)
    return wrapped


def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("auth.login"))
            if session.get("role") != role:
                # Students must never be able to reach administrator routes and vice versa.
                abort(403)
            return view_func(*args, **kwargs)
        return wrapped
    return decorator
