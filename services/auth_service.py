"""Authentication service: password hashing/verification and login logic."""

from werkzeug.security import generate_password_hash, check_password_hash
from models import user as user_model


def hash_password(plain_password):
    return generate_password_hash(plain_password)


def verify_password(plain_password, password_hash):
    return check_password_hash(password_hash, plain_password)


def authenticate(email, password):
    """
    Returns the user dict on success, or None on failure.
    Never reveals whether the email or the password was the wrong part
    (prevents user enumeration).
    """
    account = user_model.get_user_by_email(email)
    if not account:
        return None
    if not verify_password(password, account["password_hash"]):
        return None
    return account
