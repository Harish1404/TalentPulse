from psycopg import connect

# Module-level PostgreSQL connection for connection pooling across Lambda invocations
# Persists between invocations within the same Lambda container
PG_CONN = None

def get_postgres_version(config):
    """
    Retrieves the PostgreSQL version using connection pooling with psycopg3.

    Reuses the module-level PG_CONN across invocations for better performance.
    Executes "SELECT version();" query to retrieve the version string.
    On connection failure or query error, resets the connection to None and raises the error.

    Connection pooling strategy:
    - First invocation: Creates a new connection and stores it in PG_CONN
    - Subsequent invocations: Reuses the existing connection if still open
    - On error: Resets PG_CONN to None to force reconnection on next invocation

    Returns:
        str: The PostgreSQL version string, or "unknown" if retrieval fails

    Raises:
        Exception: If connection or query fails
    """
    global PG_CONN
    try:
        # Create connection if not already pooled or if connection is closed
        if PG_CONN is None or PG_CONN.closed:
            PG_CONN = connect(config)

        # Execute version query and extract result using psycopg3 API
        with PG_CONN.cursor() as cur:
            cur.execute("SELECT version();")
            result = cur.fetchone()
            return result[0] if result else "unknown"
    except Exception as e:
        # Connection or query failed - reset connection and log error
        print("PostgreSQL error: %s", str(e))
        PG_CONN = None
        raise

def get_connection(config):
    global PG_CONN
    if PG_CONN is None or PG_CONN.closed:
        PG_CONN = connect(config)
    return PG_CONN


def create_user(config, username, email, password, role):
    conn = get_connection(config)
    with conn.cursor() as cur:
           
            cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role VARCHAR(100) NOT NULL,
                is_active BOOLEAN DEFAULT TRUE NOT NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
            );
            """)

            # Insert user data
            cur.execute(
                """
                INSERT INTO users (
                    username,
                    email,
                    password,
                    role
                    
                )
                VALUES (%s, %s, %s, %s)
                RETURNING id, username, email, role, is_active, created_at;
                """,
                (username, email, password, role),
            )

            user = cur.fetchone()
            conn.commit()

            return {
                "id": user[0],
                "username": user[1],
                "email": user[2],
                "role": user[3],
                "is_active": user[4],
                "created_at": user[5],
            }