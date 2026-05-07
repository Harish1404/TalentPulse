from postgres_service import get_connection


def get_user_email(config, user_id):
    """Return the email address for a user by their ID."""
    conn = get_connection(config)
    with conn.cursor() as cur:
        cur.execute("SELECT email FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()
        return row[0] if row else None


def get_user_id(config, email):
    """Return the user ID for a user by their email address."""
    conn = get_connection(config)
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        row = cur.fetchone()
        return row[0] if row else None


def count_users(config):
    """Return the total number of users in the users table."""
    conn = get_connection(config)
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM users")
        row = cur.fetchone()
        return int(row[0]) if row else 0
