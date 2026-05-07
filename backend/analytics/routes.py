import os
import logging
from typing import Optional

import jwt
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

logger = logging.getLogger(__name__)

router = APIRouter(tags=["analytics"])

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

# No own tables — queries across all shared tables.
# Each sub-query is wrapped in its own try/except so missing tables return 0/null gracefully.


def _safe_count(conn: psycopg.Connection, sql: str, params: tuple = ()) -> int:
    """Execute a COUNT query; return 0 if the table doesn't exist yet."""
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return row[0] if row and row[0] is not None else 0
    except Exception:
        logger.warning("Analytics sub-query failed (table may not exist yet): %s", sql, exc_info=True)
        return 0


def _safe_fetch(conn: psycopg.Connection, sql: str, params: tuple = ()):
    """Execute a SELECT query; return empty list if the table doesn't exist yet."""
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
            return rows, cols
    except Exception:
        logger.warning("Analytics sub-query failed (table may not exist yet): %s", sql, exc_info=True)
        return [], []


def _safe_scalar(conn: psycopg.Connection, sql: str, params: tuple = ()):
    """Execute a scalar query; return None if the table doesn't exist yet."""
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return row[0] if row else None
    except Exception:
        logger.warning("Analytics sub-query failed (table may not exist yet): %s", sql, exc_info=True)
        return None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/dashboard")
def dashboard(user=Depends(_get_current_user)):
    """Return high-level counts across all service tables."""
    with psycopg.connect(PG_CONFIG) as conn:
        total_employees = _safe_count(
            conn,
            "SELECT COUNT(*) FROM employees WHERE status = 'active'",
        )
        total_reviews = _safe_count(conn, "SELECT COUNT(*) FROM performance_reviews")
        avg_rating_raw = _safe_scalar(
            conn, "SELECT ROUND(AVG(rating)::numeric, 2) FROM performance_reviews WHERE rating IS NOT NULL"
        )
        avg_rating = float(avg_rating_raw) if avg_rating_raw is not None else None
        active_plans = _safe_count(
            conn,
            "SELECT COUNT(*) FROM development_plans WHERE status = 'active'",
        )
        completed_training = _safe_count(
            conn,
            "SELECT COUNT(*) FROM training_records WHERE status = 'completed'",
        )

    return {
        "total_employees": total_employees,
        "total_reviews": total_reviews,
        "avg_rating": avg_rating,
        "active_plans": active_plans,
        "completed_training": completed_training,
    }


@router.get("/attrition-risk")
def attrition_risk(user=Depends(_get_current_user)):
    """
    Return employees with risk scores.
    Risk factors (1 point each):
      - no performance_review in last 12 months
      - avg rating <= 2 in last 12 months
      - no active development_plan
      - no completed training in last 6 months
    """
    with psycopg.connect(PG_CONFIG) as conn:
        rows, cols = _safe_fetch(
            conn,
            """
            SELECT
                e.id AS employee_id,
                e.full_name,
                e.department,
                e.job_title,

                -- Risk factor 1: no review in last 12 months
                CASE WHEN recent_review.employee_id IS NULL THEN 1 ELSE 0 END AS no_recent_review,

                -- Risk factor 2: avg rating <= 2 in last 12 months
                CASE WHEN COALESCE(avg_rating.avg_r, 0) > 0
                          AND avg_rating.avg_r <= 2 THEN 1 ELSE 0 END AS low_avg_rating,

                -- Risk factor 3: no active development plan
                CASE WHEN active_plan.employee_id IS NULL THEN 1 ELSE 0 END AS no_active_plan,

                -- Risk factor 4: no completed training in last 6 months
                CASE WHEN recent_training.employee_id IS NULL THEN 1 ELSE 0 END AS no_recent_training,

                COALESCE(avg_rating.avg_r, NULL) AS recent_avg_rating

            FROM employees e

            LEFT JOIN (
                SELECT DISTINCT employee_id
                FROM performance_reviews
                WHERE created_at >= NOW() - INTERVAL '12 months'
            ) recent_review ON e.id = recent_review.employee_id

            LEFT JOIN (
                SELECT employee_id, AVG(rating) AS avg_r
                FROM performance_reviews
                WHERE created_at >= NOW() - INTERVAL '12 months'
                  AND rating IS NOT NULL
                GROUP BY employee_id
            ) avg_rating ON e.id = avg_rating.employee_id

            LEFT JOIN (
                SELECT DISTINCT employee_id
                FROM development_plans
                WHERE status = 'active'
            ) active_plan ON e.id = active_plan.employee_id

            LEFT JOIN (
                SELECT DISTINCT employee_id
                FROM training_records
                WHERE status = 'completed'
                  AND completed_at >= NOW() - INTERVAL '6 months'
            ) recent_training ON e.id = recent_training.employee_id

            WHERE e.status = 'active'
            ORDER BY (
                CASE WHEN recent_review.employee_id IS NULL THEN 1 ELSE 0 END
                + CASE WHEN COALESCE(avg_rating.avg_r, 0) > 0 AND avg_rating.avg_r <= 2 THEN 1 ELSE 0 END
                + CASE WHEN active_plan.employee_id IS NULL THEN 1 ELSE 0 END
                + CASE WHEN recent_training.employee_id IS NULL THEN 1 ELSE 0 END
            ) DESC, e.full_name
            """,
        )

    result = []
    for row in rows:
        rec = dict(zip(cols, row))
        risk_factors = []
        if rec.get("no_recent_review"):
            risk_factors.append("No performance review in the last 12 months")
        if rec.get("low_avg_rating"):
            risk_factors.append("Average review rating <= 2 in the last 12 months")
        if rec.get("no_active_plan"):
            risk_factors.append("No active development plan")
        if rec.get("no_recent_training"):
            risk_factors.append("No completed training in the last 6 months")

        risk_score = (
            (rec.get("no_recent_review") or 0)
            + (rec.get("low_avg_rating") or 0)
            + (rec.get("no_active_plan") or 0)
            + (rec.get("no_recent_training") or 0)
        )

        result.append({
            "employee_id": rec["employee_id"],
            "full_name": rec["full_name"],
            "department": rec["department"],
            "job_title": rec["job_title"],
            "risk_score": risk_score,
            "risk_factors": risk_factors,
            "recent_avg_rating": float(rec["recent_avg_rating"]) if rec.get("recent_avg_rating") is not None else None,
        })

    return result


@router.get("/high-potential")
def high_potential(user=Depends(_get_current_user)):
    """
    Return employees with high potential scores.
    Score factors (1 point each):
      - avg review rating >= 4
      - has active development plan
      - completed training in last 6 months
    """
    with psycopg.connect(PG_CONFIG) as conn:
        rows, cols = _safe_fetch(
            conn,
            """
            SELECT
                e.id AS employee_id,
                e.full_name,
                e.department,
                e.job_title,

                CASE WHEN COALESCE(avg_rating.avg_r, 0) >= 4 THEN 1 ELSE 0 END AS high_rating,
                CASE WHEN active_plan.employee_id IS NOT NULL THEN 1 ELSE 0 END AS has_active_plan,
                CASE WHEN recent_training.employee_id IS NOT NULL THEN 1 ELSE 0 END AS has_recent_training,

                COALESCE(avg_rating.avg_r, NULL) AS avg_rating

            FROM employees e

            LEFT JOIN (
                SELECT employee_id, AVG(rating) AS avg_r
                FROM performance_reviews
                WHERE rating IS NOT NULL
                GROUP BY employee_id
            ) avg_rating ON e.id = avg_rating.employee_id

            LEFT JOIN (
                SELECT DISTINCT employee_id
                FROM development_plans
                WHERE status = 'active'
            ) active_plan ON e.id = active_plan.employee_id

            LEFT JOIN (
                SELECT DISTINCT employee_id
                FROM training_records
                WHERE status = 'completed'
                  AND completed_at >= NOW() - INTERVAL '6 months'
            ) recent_training ON e.id = recent_training.employee_id

            WHERE e.status = 'active'
            ORDER BY (
                CASE WHEN COALESCE(avg_rating.avg_r, 0) >= 4 THEN 1 ELSE 0 END
                + CASE WHEN active_plan.employee_id IS NOT NULL THEN 1 ELSE 0 END
                + CASE WHEN recent_training.employee_id IS NOT NULL THEN 1 ELSE 0 END
            ) DESC, e.full_name
            """,
        )

    result = []
    for row in rows:
        rec = dict(zip(cols, row))
        score = (
            (rec.get("high_rating") or 0)
            + (rec.get("has_active_plan") or 0)
            + (rec.get("has_recent_training") or 0)
        )
        result.append({
            "employee_id": rec["employee_id"],
            "full_name": rec["full_name"],
            "department": rec["department"],
            "job_title": rec["job_title"],
            "high_potential_score": score,
            "avg_rating": float(rec["avg_rating"]) if rec.get("avg_rating") is not None else None,
            "has_active_plan": bool(rec.get("has_active_plan")),
            "has_recent_training": bool(rec.get("has_recent_training")),
        })

    return result


@router.get("/team-performance")
def team_performance(
    manager_id: Optional[int] = Query(None),
    user=Depends(_get_current_user),
):
    """
    Return direct reports of a manager with their latest review rating and active plan count.
    If manager_id is omitted, use the JWT user_id.
    """
    resolved_manager_id = manager_id if manager_id is not None else user.get("user_id")
    if resolved_manager_id is None:
        raise HTTPException(status_code=400, detail="manager_id is required.")

    with psycopg.connect(PG_CONFIG) as conn:
        rows, cols = _safe_fetch(
            conn,
            """
            SELECT
                e.id AS employee_id,
                e.full_name,
                e.department,
                e.job_title,
                e.status,
                latest_review.rating AS latest_rating,
                COALESCE(plan_count.cnt, 0) AS active_plan_count
            FROM employees e

            LEFT JOIN (
                SELECT DISTINCT ON (employee_id) employee_id, rating
                FROM performance_reviews
                ORDER BY employee_id, created_at DESC
            ) latest_review ON e.id = latest_review.employee_id

            LEFT JOIN (
                SELECT employee_id, COUNT(*) AS cnt
                FROM development_plans
                WHERE status = 'active'
                GROUP BY employee_id
            ) plan_count ON e.id = plan_count.employee_id

            WHERE e.manager_id = %s
            ORDER BY e.full_name
            """,
            (resolved_manager_id,),
        )

    result = []
    for row in rows:
        rec = dict(zip(cols, row))
        for k, v in rec.items():
            if hasattr(v, "isoformat"):
                rec[k] = v.isoformat()
        result.append(rec)
    return result
