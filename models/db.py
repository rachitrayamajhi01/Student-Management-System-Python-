"""
Database connection helper.

Provides a single get_db_connection() function used by every model.
All queries elsewhere in the app MUST use parameterized queries (the
%s placeholder style used by mysql-connector-python) — never build SQL
by string concatenation or f-strings with user input.
"""

import mysql.connector
from mysql.connector import Error
from config import Config


def get_db_connection():
    """
    Return a new MySQL connection using settings from Config.
    Raises mysql.connector.Error if the connection fails; callers
    (routes/services) are responsible for catching this and showing
    a friendly error instead of letting it crash the request.
    """
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
        )
        return connection
    except Error as e:
        # Re-raise so the caller can decide how to present this to the user.
        # We deliberately don't print the raw driver error to end users.
        raise Error(f"Database connection failed: {e}")


def run_query(query, params=None, fetch=False, fetch_one=False, commit=False):
    """
    Convenience wrapper for a single query.

    - fetch=True        -> returns list of dict rows
    - fetch_one=True     -> returns a single dict row (or None)
    - commit=True         -> commits the transaction (for INSERT/UPDATE/DELETE)
    - returns lastrowid when commit=True and fetch is not requested
    """
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    result = None
    try:
        cursor.execute(query, params or ())
        if fetch_one:
            result = cursor.fetchone()
        elif fetch:
            result = cursor.fetchall()
        if commit:
            connection.commit()
            if not fetch and not fetch_one:
                result = cursor.lastrowid
        return result
    finally:
        cursor.close()
        connection.close()
