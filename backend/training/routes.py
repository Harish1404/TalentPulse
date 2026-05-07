import os
import logging
from typing import Optional

import jwt
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(tags=["training"])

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


def _require_manager(user=Depends(_get_current_user)):
    if user.get("role") not in ("admin", "manager"):
        raise HTTPException(status_code=403, detail="Manager or admin access required.")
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
            CREATE TABLE IF NOT EXISTS training_records (
                id              SERIAL PRIMARY KEY,
                employee_id     INT NOT NULL,
                title           VARCHAR(300) NOT NULL,
                provider        VARCHAR(200),
                training_type   VARCHAR(100),
                hours           NUMERIC(6,2),
                status          VARCHAR(50) NOT NULL DEFAULT 'planned',
                completed_at    DATE,
                created_at      TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
    _table_ready = True


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class TrainingCreate(BaseModel):
    employee_id: int
    title: str
    provider: Optional[str] = None
    training_type: Optional[str] = None
    hours: Optional[float] = None
    status: str = "planned"
    completed_at: Optional[str] = None


class TrainingUpdate(BaseModel):
    employee_id: Optional[int] = None
    title: Optional[str] = None
    provider: Optional[str] = None
    training_type: Optional[str] = None
    hours: Optional[float] = None
    status: Optional[str] = None
    completed_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/analytics/summary")
def analytics_summary(user=Depends(_get_current_user)):
    """Return training analytics: total hours per employee, count by type, count by status."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            # Total hours per employee (join employees for full_name)
            cur.execute("""
                SELECT tr.employee_id, e.full_name,
                       ROUND(SUM(tr.hours)::numeric, 2) AS total_hours,
                       COUNT(tr.id) AS record_count
                FROM training_records tr
                LEFT JOIN employees e ON tr.employee_id = e.id
                WHERE tr.hours IS NOT NULL
                GROUP BY tr.employee_id, e.full_name
                ORDER BY total_hours DESC
            """)
            hours_rows = cur.fetchall()
            hours_per_employee = [
                {
                    "employee_id": r[0],
                    "full_name": r[1],
                    "total_hours": float(r[2]) if r[2] is not None else None,
                    "record_count": r[3],
                }
                for r in hours_rows
            ]

            # Count by training_type
            cur.execute("""
                SELECT training_type, COUNT(*) FROM training_records
                WHERE training_type IS NOT NULL
                GROUP BY training_type ORDER BY training_type
            """)
            type_rows = cur.fetchall()
            count_by_type = {r[0]: r[1] for r in type_rows}

            # Count by status
            cur.execute("""
                SELECT status, COUNT(*) FROM training_records GROUP BY status ORDER BY status
            """)
            status_rows = cur.fetchall()
            count_by_status = {r[0]: r[1] for r in status_rows}

    return {
        "hours_per_employee": hours_per_employee,
        "count_by_training_type": count_by_type,
        "count_by_status": count_by_status,
    }


@router.get("/")
def list_training_records(
    employee_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    training_type: Optional[str] = Query(None),
    user=Depends(_get_current_user),
):
    """List training records with optional filters."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            conditions = []
            params: list = []

            if employee_id is not None:
                conditions.append("employee_id = %s")
                params.append(employee_id)
            if status:
                conditions.append("status = %s")
                params.append(status)
            if training_type:
                conditions.append("training_type = %s")
                params.append(training_type)

            where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
            cur.execute(
                f"SELECT * FROM training_records {where} ORDER BY created_at DESC",
                params,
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


@router.post("/", status_code=201)
def create_training_record(body: TrainingCreate, user=Depends(_get_current_user)):
    """Create a training record."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO training_records
                        (employee_id, title, provider, training_type, hours, status, completed_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        body.employee_id,
                        body.title,
                        body.provider,
                        body.training_type,
                        body.hours,
                        body.status,
                        body.completed_at,
                    ),
                )
                new_id = cur.fetchone()[0]
        except Exception:
            logger.warning("Failed to create training record", exc_info=True)
            raise

    logger.info("Created training record id=%s for employee_id=%s", new_id, body.employee_id)
    return {"id": new_id, "message": "Training record created successfully."}


@router.get("/{record_id}")
def get_training_record(record_id: int, user=Depends(_get_current_user)):
    """Get a single training record."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM training_records WHERE id = %s", (record_id,))
            row = cur.fetchone()
            cols = [d[0] for d in cur.description]

    if not row:
        raise HTTPException(status_code=404, detail="Training record not found.")

    rec = dict(zip(cols, row))
    for k, v in rec.items():
        if hasattr(v, "isoformat"):
            rec[k] = v.isoformat()
    return rec


@router.put("/{record_id}")
def update_training_record(record_id: int, body: TrainingUpdate, user=Depends(_get_current_user)):
    """Update a training record (all fields optional)."""
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [record_id]

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE training_records SET {set_clause} WHERE id = %s RETURNING id",
                values,
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Training record not found.")

    logger.info("Updated training record id=%s", record_id)
    return {"message": "Training record updated successfully."}
