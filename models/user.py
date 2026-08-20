"""User model: handles the `users` table (authentication accounts)."""

from models.db import run_query


def get_user_by_email(email):
    return run_query(
        "SELECT * FROM users WHERE email = %s",
        (email,),
        fetch_one=True,
    )


def get_user_by_username(username):
    return run_query(
        "SELECT * FROM users WHERE username = %s",
        (username,),
        fetch_one=True,
    )


def get_user_by_id(user_id):
    return run_query(
        "SELECT * FROM users WHERE user_id = %s",
        (user_id,),
        fetch_one=True,
    )


def create_user(username, email, password_hash, role):
    return run_query(
        """
        INSERT INTO users (username, email, password_hash, role)
        VALUES (%s, %s, %s, %s)
        """,
        (username, email, password_hash, role),
        commit=True,
    )


def email_exists(email):
    row = get_user_by_email(email)
    return row is not None


def username_exists(username):
    row = get_user_by_username(username)
    return row is not None
