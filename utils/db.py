import os
import psycopg2

def load_creds(cfg: dict) -> dict:
    # Prefer env for containers; fall back to YAML config
    env = {
        "host": os.getenv("DB_HOST"),
        "port": int(os.getenv("DB_PORT") or 5432),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD") or "",
        "name": os.getenv("DB_NAME") or os.getenv("DB_DATABASE"),
        "sslmode": os.getenv("DB_SSLMODE") or "prefer",
    }
    if env["host"] and env["name"] and env["user"] is not None:
        return env
    return (cfg or {}).get("db_creds", {}) or {}

def connect(creds: dict):
    return psycopg2.connect(
        host=creds.get("host", "localhost"),
        port=creds.get("port", 5432),
        user=creds.get("user"),
        password=creds.get("password") or "",
        dbname=creds.get("name") or creds.get("database"),
        sslmode=creds.get("sslmode", "prefer"),
        connect_timeout=int(creds.get("connect_timeout", 10)),
        # TCP keepalives: a connection left idle for a long time (e.g. while
        # SNID/NGSF run) can otherwise be silently dropped in between.
        keepalives=1,
        keepalives_idle=30,
        keepalives_interval=10,
        keepalives_count=5,
    )


def is_alive(conn) -> bool:
    """True if *conn* is open and answers a trivial query."""
    if conn is None or conn.closed:
        return False
    try:
        conn.rollback()  # clear any aborted / idle-in-transaction state
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        conn.rollback()
        return True
    except Exception:
        return False