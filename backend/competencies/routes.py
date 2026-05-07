import os
import logging
from typing import Optional

import jwt
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(tags=["competencies"])

# ---------------------------------------------------------------------------
# JWT auth
# ---------------------------------------------------------------------------

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-prod")
JWT_ALGO = "HS256"
_security = HTTPBearer()


def _get_current_user(creds: HTTPAuthorizationCredentials = Depends(_security)):
    try:
        return jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALGO])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")


def _require_admin(user=Depends(_get_current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")
    return user


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

PG_CONFIG = (
    f"host={os.getenv('POSTGRES_HOST', 'localhost')} "
    f"port={os.getenv('POSTGRES_PORT', '5432')} "
    f"user={os.getenv('POSTGRES_USER', 'test')} "
    f"password={os.getenv('POSTGRES_PASS', 'test')} "
    f"dbname={os.getenv('POSTGRES_NAME', 'test')} "
    f"connect_timeout=15"
)

_table_ready = False


def _ensure_tables(conn: psycopg.Connection) -> None:
    global _table_ready
    if _table_ready:
        return
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS competencies (
                id          SERIAL PRIMARY KEY,
                name        VARCHAR(200) NOT NULL UNIQUE,
                category    VARCHAR(100),
                description TEXT,
                created_at  TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS employee_competencies (
                id              SERIAL PRIMARY KEY,
                employee_id     INT NOT NULL,
                competency_id   INT REFERENCES competencies(id) ON DELETE CASCADE,
                current_level   INT CHECK (current_level BETWEEN 1 AND 5),
                target_level    INT CHECK (target_level BETWEEN 1 AND 5),
                notes           TEXT,
                assessed_at     TIMESTAMP NOT NULL DEFAULT NOW(),
                UNIQUE(employee_id, competency_id)
            )
        """)
    _table_ready = True


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class CompetencyCreate(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None


class EmployeeCompetencyUpsert(BaseModel):
    competency_id: int
    current_level: Optional[int] = None
    target_level: Optional[int] = None
    notes: Optional[str] = None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/categories")
def list_categories(user=Depends(_get_current_user)):
    """Return distinct non-null categories."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT category FROM competencies WHERE category IS NOT NULL ORDER BY category"
            )
            rows = cur.fetchall()
    return [r[0] for r in rows]


@router.get("/gaps")
def list_gaps(
    min_gap: int = Query(1),
    user=Depends(_get_current_user),
):
    """List employees where current_level < target_level by at least min_gap."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    ec.employee_id,
                    e.full_name,
                    e.department,
                    e.job_title,
                    c.name AS competency_name,
                    c.category,
                    ec.current_level,
                    ec.target_level,
                    (ec.target_level - ec.current_level) AS gap
                FROM employee_competencies ec
                JOIN employees e ON ec.employee_id = e.id
                JOIN competencies c ON ec.competency_id = c.id
                WHERE ec.target_level IS NOT NULL
                  AND ec.current_level IS NOT NULL
                  AND (ec.target_level - ec.current_level) >= %s
                ORDER BY gap DESC, e.full_name
                """,
                (min_gap,),
            )
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]

    result = []
    for row in rows:
        rec = dict(zip(cols, row))
        for k, v in rec.items():
            if hasattr(v, "isoformat"):
                rec[k] = v.isoformat()
        result.append(rec)
    return result


@router.get("/employee/{employee_id}")
def get_employee_competencies(employee_id: int, user=Depends(_get_current_user)):
    """Get all competency assessments for an employee, joined with competency details."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    ec.id, ec.employee_id, ec.competency_id,
                    c.name AS competency_name, c.category,
                    ec.current_level, ec.target_level, ec.notes, ec.assessed_at
                FROM employee_competencies ec
                JOIN competencies c ON ec.competency_id = c.id
                WHERE ec.employee_id = %s
                ORDER BY c.name
                """,
                (employee_id,),
            )
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]

    result = []
    for row in rows:
        rec = dict(zip(cols, row))
        for k, v in rec.items():
            if hasattr(v, "isoformat"):
                rec[k] = v.isoformat()
        result.append(rec)
    return result


@router.post("/employee/{employee_id}", status_code=201)
def upsert_employee_competency(
    employee_id: int,
    body: EmployeeCompetencyUpsert,
    user=Depends(_get_current_user),
):
    """Upsert (insert or update) a competency assessment for an employee."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO employee_competencies
                        (employee_id, competency_id, current_level, target_level, notes, assessed_at)
                    VALUES (%s, %s, %s, %s, %s, NOW())
                    ON CONFLICT (employee_id, competency_id) DO UPDATE
                        SET current_level = EXCLUDED.current_level,
                            target_level  = EXCLUDED.target_level,
                            notes         = EXCLUDED.notes,
                            assessed_at   = NOW()
                    RETURNING id
                    """,
                    (
                        employee_id,
                        body.competency_id,
                        body.current_level,
                        body.target_level,
                        body.notes,
                    ),
                )
                row = cur.fetchone()
        except Exception:
            logger.warning("Failed to upsert employee competency", exc_info=True)
            raise

    logger.info(
        "Upserted competency assessment id=%s for employee_id=%s competency_id=%s",
        row[0], employee_id, body.competency_id,
    )
    return {"id": row[0], "message": "Employee competency assessment saved successfully."}


@router.get("/")
def list_competencies(
    category: Optional[str] = Query(None),
    user=Depends(_get_current_user),
):
    """List all competencies, optionally filtered by category."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            if category:
                cur.execute(
                    "SELECT * FROM competencies WHERE category = %s ORDER BY name",
                    (category,),
                )
            else:
                cur.execute("SELECT * FROM competencies ORDER BY name")
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]

    result = []
    for row in rows:
        rec = dict(zip(cols, row))
        for k, v in rec.items():
            if hasattr(v, "isoformat"):
                rec[k] = v.isoformat()
        result.append(rec)
    return result


@router.post("/", status_code=201)
def create_competency(body: CompetencyCreate, user=Depends(_require_admin)):
    """Create a new competency (admin only)."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO competencies (name, category, description)
                    VALUES (%s, %s, %s)
                    RETURNING id
                    """,
                    (body.name, body.category, body.description),
                )
                new_id = cur.fetchone()[0]
        except psycopg.errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="A competency with this name already exists.")
        except Exception:
            logger.warning("Failed to create competency", exc_info=True)
            raise

    logger.info("Created competency id=%s name=%s", new_id, body.name)
    return {"id": new_id, "message": "Competency created successfully."}
