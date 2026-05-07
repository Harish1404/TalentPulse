import os
import logging
from typing import Optional

import jwt
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr

logger = logging.getLogger(__name__)

router = APIRouter(tags=["employees"])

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
            CREATE TABLE IF NOT EXISTS employees (
                id          SERIAL PRIMARY KEY,
                user_id     INT,
                full_name   VARCHAR(200) NOT NULL,
                email       VARCHAR(255) UNIQUE NOT NULL,
                department  VARCHAR(100),
                job_title   VARCHAR(100),
                manager_id  INT REFERENCES employees(id) ON DELETE SET NULL,
                hire_date   DATE,
                status      VARCHAR(50) NOT NULL DEFAULT 'active',
                created_at  TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
    _table_ready = True


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class EmployeeCreate(BaseModel):
    full_name: str
    email: EmailStr
    department: Optional[str] = None
    job_title: Optional[str] = None
    manager_id: Optional[int] = None
    hire_date: Optional[str] = None


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    job_title: Optional[str] = None
    manager_id: Optional[int] = None
    hire_date: Optional[str] = None
    status: Optional[str] = None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/departments")
def list_departments(user=Depends(_get_current_user)):
    """Return list of distinct non-null departments."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT department FROM employees WHERE department IS NOT NULL ORDER BY department"
            )
            rows = cur.fetchall()
    return [r[0] for r in rows]


@router.get("/")
def list_employees(
    search: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    status: Optional[str] = Query("active"),
    user=Depends(_get_current_user),
):
    """List employees with optional filters and manager name join."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            conditions = []
            params: list = []

            if search:
                conditions.append(
                    "(e.full_name ILIKE %s OR e.email ILIKE %s OR e.job_title ILIKE %s)"
                )
                like = f"%{search}%"
                params.extend([like, like, like])

            if department:
                conditions.append("e.department = %s")
                params.append(department)

            if status:
                conditions.append("e.status = %s")
                params.append(status)

            where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

            cur.execute(
                f"""
                SELECT e.id, e.user_id, e.full_name, e.email, e.department,
                       e.job_title, e.manager_id, m.full_name AS manager_name,
                       e.hire_date, e.status, e.created_at
                FROM employees e
                LEFT JOIN employees m ON e.manager_id = m.id
                {where}
                ORDER BY e.full_name
                """,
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
def create_employee(body: EmployeeCreate, user=Depends(_require_manager)):
    """Create a new employee record."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO employees
                        (full_name, email, department, job_title, manager_id, hire_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        body.full_name,
                        body.email,
                        body.department,
                        body.job_title,
                        body.manager_id,
                        body.hire_date,
                    ),
                )
                new_id = cur.fetchone()[0]
        except psycopg.errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="An employee with this email already exists.")
        except Exception:
            logger.warning("Failed to create employee", exc_info=True)
            raise

    logger.info("Created employee id=%s email=%s", new_id, body.email)
    return {"id": new_id, "message": "Employee created successfully."}


@router.get("/{employee_id}")
def get_employee(employee_id: int, user=Depends(_get_current_user)):
    """Get a single employee with manager name join."""
    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.id, e.user_id, e.full_name, e.email, e.department,
                       e.job_title, e.manager_id, m.full_name AS manager_name,
                       e.hire_date, e.status, e.created_at
                FROM employees e
                LEFT JOIN employees m ON e.manager_id = m.id
                WHERE e.id = %s
                """,
                (employee_id,),
            )
            row = cur.fetchone()
            cols = [d[0] for d in cur.description]

    if not row:
        raise HTTPException(status_code=404, detail="Employee not found.")

    rec = dict(zip(cols, row))
    for k, v in rec.items():
        if hasattr(v, "isoformat"):
            rec[k] = v.isoformat()
    return rec


@router.put("/{employee_id}")
def update_employee(employee_id: int, body: EmployeeUpdate, user=Depends(_require_manager)):
    """Update an employee record (all fields optional)."""
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [employee_id]

    with psycopg.connect(PG_CONFIG) as conn:
        _ensure_tables(conn)
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE employees SET {set_clause} WHERE id = %s RETURNING id",
                values,
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Employee not found.")

    logger.info("Updated employee id=%s fields=%s", employee_id, list(updates.keys()))
    return {"message": "Employee updated successfully."}
