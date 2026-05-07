import os
import logging
from typing import Optional

import jwt
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(tags=["performance"])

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
            CREATE TABLE IF NOT EXISTS performance_reviews (
                id              SERIAL PRIMARY KEY,
                employee_id     INT NOT NULL,
                reviewer_id     INT,
                reviewer_email  VARCHAR(255),
                period          VARCHAR(50) NOT NULL,
                rating          INT CHECK (rating BETWEEN 1 AND 5),
                strengths       TEXT,
                improvements    TEXT,
                comments        TEXT,
                status          VARCHAR(50) NOT NULL DEFAULT 'draft',
                submitted_at    TIMESTAMP,
                created_at      TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
    _table_ready = True


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class ReviewCreate(BaseModel):
    employee_id: int
    period: str
    rating: Optional[int] = None
    strengths: Optional[str] = None
    improvements: Optional[str] = None
    comments: Optional[str] = None
    status: str = "draft"


class ReviewUpdate(BaseModel):
    employee_id: Optional[int] = None
    period: Optional[str] = None
    rating: Optional[int] = None
    strengths: Optional[str] = None
    improvements: Optional[str] = None
    comments: Optional[str] = None
    status: Optional[str] = None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/analytics/summary")
def analytics_summary(user=Depends(_get_current_user)):
    """Return aggregate: avg rating per department, count by status, count by rating."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            # Average rating per department (join employees table)
            cur.execute("""
                SELECT e.department, ROUND(AVG(pr.rating)::numeric, 2) AS avg_rating, COUNT(pr.id) AS review_count
                FROM performance_reviews pr
                JOIN employees e ON pr.employee_id = e.id
                WHERE pr.rating IS NOT NULL AND e.department IS NOT NULL
                GROUP BY e.department
                ORDER BY e.department
            """)
            dept_rows = cur.fetchall()
            avg_by_department = [
                {"department": r[0], "avg_rating": float(r[1]) if r[1] is not None else None, "review_count": r[2]}
                for r in dept_rows
            ]

            # Count by status
            cur.execute("""
                SELECT status, COUNT(*) FROM performance_reviews GROUP BY status ORDER BY status
            """)
            status_rows = cur.fetchall()
            count_by_status = {r[0]: r[1] for r in status_rows}

            # Count by rating
            cur.execute("""
                SELECT rating, COUNT(*) FROM performance_reviews
                WHERE rating IS NOT NULL
                GROUP BY rating ORDER BY rating
            """)
            rating_rows = cur.fetchall()
            count_by_rating = {str(r[0]): r[1] for r in rating_rows}

    return {
        "avg_rating_by_department": avg_by_department,
        "count_by_status": count_by_status,
        "count_by_rating": count_by_rating,
    }


@router.get("/")
def list_reviews(
    employee_id: Optional[int] = Query(None),
    period: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    user=Depends(_get_current_user),
):
    """List reviews with optional filters."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            conditions = []
            params: list = []

            if employee_id is not None:
                conditions.append("employee_id = %s")
                params.append(employee_id)
            if period:
                conditions.append("period = %s")
                params.append(period)
            if status:
                conditions.append("status = %s")
                params.append(status)

            where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
            cur.execute(
                f"SELECT * FROM performance_reviews {where} ORDER BY created_at DESC",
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
def create_review(body: ReviewCreate, user=Depends(_get_current_user)):
    """Create a performance review."""
    reviewer_email = user.get("sub")
    reviewer_id = user.get("user_id")

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO performance_reviews
                        (employee_id, reviewer_id, reviewer_email, period, rating,
                         strengths, improvements, comments, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        body.employee_id,
                        reviewer_id,
                        reviewer_email,
                        body.period,
                        body.rating,
                        body.strengths,
                        body.improvements,
                        body.comments,
                        body.status,
                    ),
                )
                new_id = cur.fetchone()[0]
        except Exception:
            logger.warning("Failed to create performance review", exc_info=True)
            raise

    logger.info("Created performance review id=%s for employee_id=%s", new_id, body.employee_id)
    return {"id": new_id, "message": "Performance review created successfully."}


@router.get("/{review_id}")
def get_review(review_id: int, user=Depends(_get_current_user)):
    """Get a single performance review."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM performance_reviews WHERE id = %s", (review_id,))
            row = cur.fetchone()
            cols = [d[0] for d in cur.description]

    if not row:
        raise HTTPException(status_code=404, detail="Performance review not found.")

    rec = dict(zip(cols, row))
    for k, v in rec.items():
        if hasattr(v, "isoformat"):
            rec[k] = v.isoformat()
    return rec


@router.put("/{review_id}")
def update_review(review_id: int, body: ReviewUpdate, user=Depends(_get_current_user)):
    """Update a performance review; auto-sets submitted_at when status -> submitted."""
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    # If status is being set to 'submitted', also set submitted_at
    extra_sql = ""
    if updates.get("status") == "submitted":
        extra_sql = ", submitted_at = NOW()"

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [review_id]

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE performance_reviews SET {set_clause}{extra_sql} WHERE id = %s RETURNING id",
                values,
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Performance review not found.")

    logger.info("Updated performance review id=%s", review_id)
    return {"message": "Performance review updated successfully."}
