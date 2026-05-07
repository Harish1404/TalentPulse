import os
import logging
from datetime import datetime, timedelta, timezone
from enum import Enum
import base64
import hashlib
import hmac
import os as _os
import jwt
import psycopg
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

logger = logging.getLogger(__name__)

router = APIRouter(tags=["auth"])

# ---------------------------------------------------------------------------
# Roles
# ---------------------------------------------------------------------------

class Role(str, Enum):
    admin = "admin"
    manager = "manager"
    employee = "employee"

# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email:    EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    role:         str

# ---------------------------------------------------------------------------
# Password hashing  (PBKDF2-HMAC-SHA256, 260 000 iterations — no native libs)
# ---------------------------------------------------------------------------

_ITERATIONS = 260_000

def hash_password(plain: str) -> str:
    salt = _os.urandom(16)
    dk   = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt, _ITERATIONS)
    return base64.b64encode(salt + dk).decode()

def verify_password(plain: str, hashed: str) -> bool:
    raw       = base64.b64decode(hashed.encode())
    salt, stored = raw[:16], raw[16:]
    dk = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt, _ITERATIONS)
    return hmac.compare_digest(dk, stored)

# ---------------------------------------------------------------------------
# JWT
# ---------------------------------------------------------------------------

JWT_SECRET  = os.getenv("JWT_SECRET", "dev-secret-change-in-prod")
JWT_ALGO    = "HS256"
JWT_EXPIRE  = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

def create_access_token(user_id: int, email: str, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE)
    payload = {
        "sub":     email,
        "user_id": user_id,
        "role":    role,
        "exp":     expire,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

PG_CONFIG = (
    f"host={os.getenv('POSTGRES_HOST', 'localhost')} "
    f"port={os.getenv('POSTGRES_PORT', '5432')} "
    f"user={os.getenv('POSTGRES_USER', 'test')} "
    f"password={os.getenv('POSTGRES_PASS', 'test')} "
    f"dbname={os.getenv('POSTGRES_NAME', 'test')} "
    f"connect_timeout=15"
)

_table_ready = False  # initialised once per Lambda container (warm start cache)

def _ensure_users_table(conn: psycopg.Connection) -> None:
    global _table_ready
    if _table_ready:
        return
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id            SERIAL PRIMARY KEY,
                username      VARCHAR(100) UNIQUE NOT NULL,
                email         VARCHAR(255) UNIQUE NOT NULL,
                password_hash TEXT        NOT NULL,
                role          VARCHAR(50) NOT NULL,
                is_verified   BOOLEAN     NOT NULL DEFAULT FALSE,
                is_active     BOOLEAN     NOT NULL DEFAULT TRUE,
                created_at    TIMESTAMP   NOT NULL DEFAULT NOW()
            )
        """)
    _table_ready = True

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest):
    """Create a new account and return an access token."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_users_table(conn)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM users")
                count = cur.fetchone()[0] or 0
                assigned_role = Role.admin if count == 0 else Role.employee

                cur.execute(
                    "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s) RETURNING id",
                    (req.username, req.email, hash_password(req.password), assigned_role.value),
                )
                user_id = cur.fetchone()[0]
        except psycopg.errors.UniqueViolation:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email or username already exists.",
            )

    logger.info("Registered user %s with role %s", req.email, assigned_role.value)
    token = create_access_token(user_id, req.email, assigned_role.value)
    return TokenResponse(access_token=token, role=assigned_role.value)



@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    """Authenticate and return an access token."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_users_table(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, password_hash, role FROM users WHERE email = %s",
                (req.email,),
            )
            row = cur.fetchone()

    if not row or not verify_password(req.password, row[1]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    user_id, _, role = row
    logger.info("Login successful for %s (role: %s)", req.email, role)
    token = create_access_token(user_id, req.email, role)
    return TokenResponse(access_token=token, role=role)

