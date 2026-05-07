import os
import logging
from typing import Optional

import jwt
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(tags=["development"])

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
            CREATE TABLE IF NOT EXISTS development_plans (
                id          SERIAL PRIMARY KEY,
                employee_id INT NOT NULL,
                title       VARCHAR(300) NOT NULL,
                description TEXT,
                target_date DATE,
                status      VARCHAR(50) NOT NULL DEFAULT 'active',
                created_by  VARCHAR(255),
                created_at  TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id          SERIAL PRIMARY KEY,
                plan_id     INT REFERENCES development_plans(id) ON DELETE CASCADE,
                employee_id INT NOT NULL,
                title       VARCHAR(300) NOT NULL,
                description TEXT,
                target_date DATE,
                progress    INT NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
                status      VARCHAR(50) NOT NULL DEFAULT 'in_progress',
                created_at  TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
    _table_ready = True


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class PlanCreate(BaseModel):
    employee_id: int
    title: str
    description: Optional[str] = None
    target_date: Optional[str] = None
    status: str = "active"


class PlanUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    target_date: Optional[str] = None
    status: Optional[str] = None
    employee_id: Optional[int] = None


class GoalCreate(BaseModel):
    plan_id: int
    employee_id: int
    title: str
    description: Optional[str] = None
    target_date: Optional[str] = None
    progress: int = 0
    status: str = "in_progress"


class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    target_date: Optional[str] = None
    progress: Optional[int] = None
    status: Optional[str] = None


# ---------------------------------------------------------------------------
# Routes — Plans
# ---------------------------------------------------------------------------

@router.get("/plans")
def list_plans(
    employee_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    user=Depends(_get_current_user),
):
    """List development plans with optional filters."""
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

            where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
            cur.execute(
                f"SELECT * FROM development_plans {where} ORDER BY created_at DESC",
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


@router.post("/plans", status_code=201)
def create_plan(body: PlanCreate, user=Depends(_get_current_user)):
    """Create a development plan."""
    created_by = user.get("sub")

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO development_plans
                        (employee_id, title, description, target_date, status, created_by)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        body.employee_id,
                        body.title,
                        body.description,
                        body.target_date,
                        body.status,
                        created_by,
                    ),
                )
                new_id = cur.fetchone()[0]
        except Exception:
            logger.warning("Failed to create development plan", exc_info=True)
            raise

    logger.info("Created development plan id=%s for employee_id=%s", new_id, body.employee_id)
    return {"id": new_id, "message": "Development plan created successfully."}


@router.get("/plans/{plan_id}")
def get_plan(plan_id: int, user=Depends(_get_current_user)):
    """Get a plan along with its goals."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM development_plans WHERE id = %s", (plan_id,))
            plan_row = cur.fetchone()
            plan_cols = [d[0] for d in cur.description]

            if not plan_row:
                raise HTTPException(status_code=404, detail="Development plan not found.")

            cur.execute(
                "SELECT * FROM goals WHERE plan_id = %s ORDER BY created_at",
                (plan_id,),
            )
            goal_rows = cur.fetchall()
            goal_cols = [d[0] for d in cur.description]

    plan = dict(zip(plan_cols, plan_row))
    for k, v in plan.items():
        if hasattr(v, "isoformat"):
            plan[k] = v.isoformat()

    goals = []
    for row in goal_rows:
        rec = dict(zip(goal_cols, row))
        for k, v in rec.items():
            if hasattr(v, "isoformat"):
                rec[k] = v.isoformat()
        goals.append(rec)

    plan["goals"] = goals
    return plan


@router.put("/plans/{plan_id}")
def update_plan(plan_id: int, body: PlanUpdate, user=Depends(_get_current_user)):
    """Update a development plan (all fields optional)."""
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [plan_id]

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE development_plans SET {set_clause} WHERE id = %s RETURNING id",
                values,
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Development plan not found.")

    logger.info("Updated development plan id=%s", plan_id)
    return {"message": "Development plan updated successfully."}


# ---------------------------------------------------------------------------
# Routes — Goals
# ---------------------------------------------------------------------------

@router.get("/goals")
def list_goals(
    employee_id: Optional[int] = Query(None),
    plan_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    user=Depends(_get_current_user),
):
    """List goals with optional filters."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            conditions = []
            params: list = []

            if employee_id is not None:
                conditions.append("employee_id = %s")
                params.append(employee_id)
            if plan_id is not None:
                conditions.append("plan_id = %s")
                params.append(plan_id)
            if status:
                conditions.append("status = %s")
                params.append(status)

            where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
            cur.execute(
                f"SELECT * FROM goals {where} ORDER BY created_at DESC",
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


@router.post("/goals", status_code=201)
def create_goal(body: GoalCreate, user=Depends(_get_current_user)):
    """Create a goal."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO goals
                        (plan_id, employee_id, title, description, target_date, progress, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        body.plan_id,
                        body.employee_id,
                        body.title,
                        body.description,
                        body.target_date,
                        body.progress,
                        body.status,
                    ),
                )
                new_id = cur.fetchone()[0]
        except Exception:
            logger.warning("Failed to create goal", exc_info=True)
            raise

    logger.info("Created goal id=%s plan_id=%s", new_id, body.plan_id)
    return {"id": new_id, "message": "Goal created successfully."}


@router.put("/goals/{goal_id}")
def update_goal(goal_id: int, body: GoalUpdate, user=Depends(_get_current_user)):
    """Update a goal's progress/status/title (all optional)."""
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [goal_id]

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE goals SET {set_clause} WHERE id = %s RETURNING id",
                values,
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Goal not found.")

    logger.info("Updated goal id=%s", goal_id)
    return {"message": "Goal updated successfully."}
