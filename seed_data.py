"""
Seed script: inserts ~100 rows into every table.
Run: python seed_data.py
"""

import hashlib
import os
import random
from datetime import date, datetime, timedelta

import psycopg

# ── connection ──────────────────────────────────────────────────────────────
DSN = "host=127.0.0.1 port=5432 user=harish password=1404 dbname=TalentPulse connect_timeout=15"

# ── helpers ─────────────────────────────────────────────────────────────────
def _hash(pw: str) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), b"seed_salt", 260_000)
    return dk.hex()

def rand_date(start_year=2018, end_year=2024) -> date:
    start = date(start_year, 1, 1)
    end   = date(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))

def rand_past_date(days_back=730) -> date:
    return date.today() - timedelta(days=random.randint(0, days_back))

def rand_future_date(days_ahead=365) -> date:
    return date.today() + timedelta(days=random.randint(30, days_ahead))

# ── reference data ───────────────────────────────────────────────────────────
FIRST_NAMES = [
    "Alice","Bob","Carol","David","Eva","Frank","Grace","Henry","Isla","James",
    "Karen","Leo","Mia","Nathan","Olivia","Paul","Quinn","Rachel","Sam","Tina",
    "Uma","Victor","Wendy","Xavier","Yara","Zane","Amber","Brian","Chloe","Derek",
    "Emily","Felix","Gina","Harold","Irene","Jake","Kelly","Liam","Monica","Nick",
    "Ophelia","Pete","Queenie","Roger","Sandra","Tom","Ursula","Vince","Wanda","Xander",
    "Yasmine","Zack","Aaron","Beth","Chris","Diana","Ethan","Fiona","George","Hannah",
    "Ivan","Julia","Kevin","Laura","Mark","Nancy","Oscar","Patricia","Quincy","Rosa",
    "Steve","Teresa","Umar","Violet","Walter","Xena","Yvonne","Zara","Adrian","Bella",
    "Cameron","Donna","Elias","Faith","Gus","Holly","Igor","Jade","Kirk","Lily",
    "Mason","Nora","Otto","Priya","Ravi","Sasha","Tyler","Uriel","Vera","Will",
]

LAST_NAMES = [
    "Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez",
    "Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin",
    "Lee","Perez","Thompson","White","Harris","Sanchez","Clark","Ramirez","Lewis","Robinson",
    "Walker","Young","Allen","King","Wright","Scott","Torres","Nguyen","Hill","Flores",
    "Green","Adams","Nelson","Baker","Hall","Rivera","Campbell","Mitchell","Carter","Roberts",
    "Kumar","Patel","Shah","Rao","Sharma","Nair","Iyer","Reddy","Gupta","Singh",
    "Chen","Wang","Zhang","Liu","Li","Zhou","Huang","Yang","Wu","Xu",
    "O'Brien","Murphy","Walsh","Kelly","Sullivan","Casey","Flynn","Burke","Collins","Hayes",
    "Müller","Schmidt","Schneider","Fischer","Weber","Meyer","Wagner","Becker","Hoffmann","Koch",
    "Dupont","Dubois","Leroy","Moreau","Laurent","Simon","Bernard","Thomas","Robert","Richard",
]

DEPARTMENTS = ["Engineering","Product","Marketing","Sales","HR","Finance","Operations","Legal","Design","Data Science"]

ENGINEERING_TITLES  = ["Software Engineer","Senior Software Engineer","Staff Engineer","Principal Engineer","Engineering Manager","Frontend Developer","Backend Developer","DevOps Engineer","QA Engineer","Site Reliability Engineer"]
PRODUCT_TITLES      = ["Product Manager","Senior Product Manager","Director of Product","Product Analyst","UX Researcher","Product Designer"]
MARKETING_TITLES    = ["Marketing Manager","Content Strategist","SEO Specialist","Brand Manager","Growth Hacker","Digital Marketing Analyst"]
SALES_TITLES        = ["Account Executive","Sales Manager","Business Development Rep","Sales Engineer","VP of Sales","Customer Success Manager"]
HR_TITLES           = ["HR Manager","Recruiter","Talent Acquisition Specialist","HR Business Partner","Learning & Development Manager","Compensation Analyst"]
FINANCE_TITLES      = ["Financial Analyst","Accountant","Controller","CFO","Finance Manager","Treasury Analyst","Tax Specialist"]
OPERATIONS_TITLES   = ["Operations Manager","Project Manager","Business Analyst","Supply Chain Analyst","Process Engineer","COO"]
LEGAL_TITLES        = ["Legal Counsel","Paralegal","Compliance Officer","Contract Manager","Privacy Officer"]
DESIGN_TITLES       = ["UX Designer","UI Designer","Product Designer","Graphic Designer","Design Lead","Creative Director"]
DATASCIENCE_TITLES  = ["Data Scientist","Data Engineer","ML Engineer","Analytics Engineer","Data Analyst","Research Scientist"]

DEPT_TITLES = {
    "Engineering":   ENGINEERING_TITLES,
    "Product":       PRODUCT_TITLES,
    "Marketing":     MARKETING_TITLES,
    "Sales":         SALES_TITLES,
    "HR":            HR_TITLES,
    "Finance":       FINANCE_TITLES,
    "Operations":    OPERATIONS_TITLES,
    "Legal":         LEGAL_TITLES,
    "Design":        DESIGN_TITLES,
    "Data Science":  DATASCIENCE_TITLES,
}

TRAINING_TITLES = [
    "Python for Data Science","Advanced React Patterns","Leadership Essentials","Effective Communication",
    "AWS Solutions Architect","Machine Learning Fundamentals","Project Management Professional",
    "Agile & Scrum Mastery","SQL and Database Design","Docker & Kubernetes","Cybersecurity Basics",
    "Financial Modeling in Excel","Negotiation Skills","Design Thinking Workshop","GraphQL API Development",
    "Emotional Intelligence at Work","Terraform Infrastructure as Code","Product Management Fundamentals",
    "Technical Writing Workshop","Public Speaking & Presentations","Git & GitHub for Teams",
    "Data Visualization with Tableau","Hiring for Culture Add","GDPR & Data Privacy Compliance",
    "Microservices Architecture","Time Management & Prioritization","Diversity, Equity & Inclusion",
    "Serverless Architecture on AWS","Performance Coaching for Managers","REST API Best Practices",
]

TRAINING_PROVIDERS = [
    "Coursera","Udemy","LinkedIn Learning","Pluralsight","A Cloud Guru",
    "O'Reilly Learning","edX","Internal L&D Team","Skillsoft","DataCamp",
]

TRAINING_TYPES = ["online","in-person","workshop","certification","conference","self-study"]
TRAINING_STATUSES = ["planned","in_progress","completed","enrolled","not_started"]

COMPETENCY_DATA = [
    ("Python Programming",          "Technical"),
    ("JavaScript / TypeScript",     "Technical"),
    ("SQL & Database Design",       "Technical"),
    ("System Design",               "Technical"),
    ("Cloud Architecture (AWS)",    "Technical"),
    ("DevOps & CI/CD",              "Technical"),
    ("Data Analysis",               "Technical"),
    ("Machine Learning",            "Technical"),
    ("API Design",                  "Technical"),
    ("Security Best Practices",     "Technical"),
    ("Leadership",                  "Leadership"),
    ("Strategic Thinking",          "Leadership"),
    ("Decision Making",             "Leadership"),
    ("Conflict Resolution",         "Leadership"),
    ("Coaching & Mentoring",        "Leadership"),
    ("Change Management",           "Leadership"),
    ("Communication",               "Soft Skills"),
    ("Collaboration & Teamwork",    "Soft Skills"),
    ("Adaptability",                "Soft Skills"),
    ("Time Management",             "Soft Skills"),
    ("Problem Solving",             "Soft Skills"),
    ("Critical Thinking",           "Soft Skills"),
    ("Customer Focus",              "Business"),
    ("Business Acumen",             "Business"),
    ("Stakeholder Management",      "Business"),
    ("Project Management",          "Business"),
    ("Agile Methodology",           "Business"),
    ("Product Thinking",            "Business"),
    ("Financial Literacy",          "Business"),
    ("Data-Driven Decision Making", "Business"),
]

PLAN_TITLES = [
    "Transition to Staff Engineer","Improve Public Speaking","Develop Data Engineering Skills",
    "Prepare for People Management","Strengthen Financial Acumen","Build Cloud Expertise",
    "Enhance Product Sense","Grow Sales Pipeline Skills","Develop Cross-Functional Leadership",
    "Master Advanced Python","Improve Customer Communication","Build Machine Learning Portfolio",
    "Gain Project Management Certification","Deepen Security Knowledge","Develop Coaching Skills",
    "Expand Business Development Skills","Improve Technical Writing","Master System Design",
    "Build Agile Facilitation Skills","Develop Strategic Planning Competency",
]

GOAL_TITLES = [
    "Complete AWS Solutions Architect exam","Deliver 3 internal tech talks","Mentor 2 junior engineers",
    "Lead a cross-functional project","Reduce system latency by 20%","Publish a technical blog post",
    "Complete PMP certification","Improve team velocity by 15%","Onboard 5 enterprise clients",
    "Develop a new product feature end-to-end","Create onboarding documentation","Reduce customer churn by 10%",
    "Build and deploy an ML model to production","Improve code review turnaround time","Lead quarterly OKR planning",
    "Complete a data engineering course","Facilitate 2 design thinking workshops","Achieve 95% test coverage",
    "Close 10 new accounts this quarter","Complete GDPR compliance training",
]

STRENGTHS  = ["Excellent problem solver","Strong communicator","Highly collaborative","Technically rigorous","Customer-obsessed","Data-driven mindset","Great at mentoring","Consistent delivery","Strong leadership","Innovative thinker"]
IMPROVEMENTS = ["Could delegate more","Needs to improve documentation","Should speak up more in meetings","Needs to deepen technical skills","Can improve cross-team communication","Should prioritize better","Needs to build executive presence","Can strengthen strategic thinking","Should improve time estimation","Needs more focus on quality"]
COMMENTS = ["Outstanding quarter — exceeded all OKRs.","Solid performance with room to grow.","Showing great improvement from last review.","Key contributor to team success.","Struggling with workload management this period.","Strong technical delivery but soft skills need work.","Excellent culture fit and attitude.","Needs support to reach next level.","A top performer on every metric.","Consistent and reliable — well done."]

# ─────────────────────────────────────────────────────────────────────────────

def create_tables(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id            SERIAL PRIMARY KEY,
                username      VARCHAR(100) UNIQUE NOT NULL,
                email         VARCHAR(255) UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role          VARCHAR(50)  NOT NULL DEFAULT 'employee',
                is_verified   BOOLEAN NOT NULL DEFAULT TRUE,
                is_active     BOOLEAN NOT NULL DEFAULT TRUE,
                created_at    TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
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
        cur.execute("""
            CREATE TABLE IF NOT EXISTS performance_reviews (
                id             SERIAL PRIMARY KEY,
                employee_id    INT NOT NULL,
                reviewer_id    INT NOT NULL,
                reviewer_email VARCHAR(255),
                period         VARCHAR(50),
                rating         INT CHECK (rating BETWEEN 1 AND 5),
                strengths      TEXT,
                improvements   TEXT,
                comments       TEXT,
                status         VARCHAR(50) NOT NULL DEFAULT 'submitted',
                submitted_at   TIMESTAMP,
                created_at     TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS training_records (
                id            SERIAL PRIMARY KEY,
                employee_id   INT NOT NULL,
                title         VARCHAR(300) NOT NULL,
                provider      VARCHAR(200),
                training_type VARCHAR(100),
                hours         NUMERIC(6,2),
                status        VARCHAR(50) NOT NULL DEFAULT 'planned',
                completed_at  DATE,
                created_at    TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS competencies (
                id          SERIAL PRIMARY KEY,
                name        VARCHAR(200) UNIQUE NOT NULL,
                category    VARCHAR(100),
                description TEXT,
                created_at  TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS employee_competencies (
                id            SERIAL PRIMARY KEY,
                employee_id   INT NOT NULL,
                competency_id INT NOT NULL REFERENCES competencies(id) ON DELETE CASCADE,
                current_level INT CHECK (current_level BETWEEN 1 AND 5),
                target_level  INT CHECK (target_level BETWEEN 1 AND 5),
                notes         TEXT,
                assessed_at   TIMESTAMP NOT NULL DEFAULT NOW(),
                UNIQUE (employee_id, competency_id)
            )
        """)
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
                plan_id     INT NOT NULL REFERENCES development_plans(id) ON DELETE CASCADE,
                employee_id INT NOT NULL,
                title       VARCHAR(300) NOT NULL,
                description TEXT,
                target_date DATE,
                progress    INT NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
                status      VARCHAR(50) NOT NULL DEFAULT 'in_progress',
                created_at  TIMESTAMP NOT NULL DEFAULT NOW()
            )
        """)
    conn.commit()
    print("  ✓ Tables ensured")


def seed_users(conn: psycopg.Connection, n: int = 100) -> list[int]:
    existing = 0
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM users")
        existing = cur.fetchone()[0]

    if existing >= n:
        print(f"  ✓ users — already has {existing} rows, skipping")
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users ORDER BY id LIMIT %s", (n,))
            return [r[0] for r in cur.fetchall()]

    rows = []
    used_emails = set()
    roles = ["admin"] + ["manager"] * 10 + ["employee"] * 89

    for i in range(n):
        first = FIRST_NAMES[i % len(FIRST_NAMES)]
        last  = LAST_NAMES[i % len(LAST_NAMES)]
        base  = f"{first.lower()}.{last.lower()}"
        email = f"{base}@acmecorp.example"
        if email in used_emails:
            email = f"{base}{i}@acmecorp.example"
        used_emails.add(email)
        username = email.split("@")[0]
        rows.append((username, email, _hash("Password123!"), roles[i]))

    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO users (username, email, password_hash, role) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
            rows,
        )
    conn.commit()

    with conn.cursor() as cur:
        cur.execute("SELECT id FROM users ORDER BY id LIMIT %s", (n,))
        ids = [r[0] for r in cur.fetchall()]

    print(f"  ✓ users — inserted {len(rows)} rows (total: {len(ids)})")
    return ids


def seed_employees(conn: psycopg.Connection, user_ids: list[int], n: int = 100) -> list[int]:
    existing = 0
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM employees")
        existing = cur.fetchone()[0]

    if existing >= n:
        print(f"  ✓ employees — already has {existing} rows, skipping")
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM employees ORDER BY id LIMIT %s", (n,))
            return [r[0] for r in cur.fetchall()]

    # Phase 1: insert managers first (no manager_id) — first 10
    managers = []
    used_emails: set[str] = set()

    phase1 = []
    for i in range(10):
        first = FIRST_NAMES[i]
        last  = LAST_NAMES[i]
        dept  = DEPARTMENTS[i % len(DEPARTMENTS)]
        title = random.choice(DEPT_TITLES[dept])
        base  = f"{first.lower()}.{last.lower()}"
        email = f"{base}.emp@acmecorp.example"
        if email in used_emails:
            email = f"{base}{i}.emp@acmecorp.example"
        used_emails.add(email)
        uid = user_ids[i] if i < len(user_ids) else None
        phase1.append((uid, f"{first} {last}", email, dept, title, None, rand_date(2015, 2020).isoformat()))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO employees (user_id, full_name, email, department, job_title, manager_id, hire_date)
               VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING id""",
            phase1,
        )
        # Can't use RETURNING with ON CONFLICT easily; fetch separately
    conn.commit()

    with conn.cursor() as cur:
        cur.execute("SELECT id FROM employees ORDER BY id LIMIT 10")
        managers = [r[0] for r in cur.fetchall()]

    # Phase 2: remaining 90 employees with manager_id
    phase2 = []
    for i in range(10, n):
        first = FIRST_NAMES[i % len(FIRST_NAMES)]
        last  = LAST_NAMES[i % len(LAST_NAMES)]
        dept  = DEPARTMENTS[i % len(DEPARTMENTS)]
        title = random.choice(DEPT_TITLES[dept])
        base  = f"{first.lower()}.{last.lower()}"
        email = f"{base}.emp{i}@acmecorp.example"
        used_emails.add(email)
        uid = user_ids[i] if i < len(user_ids) else None
        mgr_id = random.choice(managers) if managers else None
        phase2.append((uid, f"{first} {last}", email, dept, title, mgr_id, rand_date(2018, 2024).isoformat()))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO employees (user_id, full_name, email, department, job_title, manager_id, hire_date)
               VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            phase2,
        )
    conn.commit()

    with conn.cursor() as cur:
        cur.execute("SELECT id FROM employees ORDER BY id LIMIT %s", (n,))
        ids = [r[0] for r in cur.fetchall()]

    print(f"  ✓ employees — inserted rows (total: {len(ids)})")
    return ids


def seed_performance_reviews(conn: psycopg.Connection, emp_ids: list[int], n: int = 100) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM performance_reviews")
        if cur.fetchone()[0] >= n:
            print(f"  ✓ performance_reviews — already has enough rows, skipping")
            return

    quarters = ["Q1 2024","Q2 2024","Q3 2024","Q4 2024","Q1 2025","Q2 2025","Q3 2025","Q4 2025"]
    statuses = ["submitted", "submitted", "submitted", "draft"]

    rows = []
    for i in range(n):
        emp_id      = emp_ids[i % len(emp_ids)]
        reviewer_id = emp_ids[(i + 3) % len(emp_ids)]
        rev_idx     = (i + 3) % len(emp_ids)
        fn = FIRST_NAMES[rev_idx % len(FIRST_NAMES)]
        ln = LAST_NAMES[rev_idx % len(LAST_NAMES)]
        reviewer_email = f"{fn.lower()}.{ln.lower()}.emp{rev_idx}@acmecorp.example"
        period      = quarters[i % len(quarters)]
        rating      = random.randint(2, 5)
        strength    = random.choice(STRENGTHS)
        improvement = random.choice(IMPROVEMENTS)
        comment     = random.choice(COMMENTS)
        status      = random.choice(statuses)
        submitted   = datetime.now() - timedelta(days=random.randint(1, 180))
        rows.append((emp_id, reviewer_id, reviewer_email, period, rating, strength, improvement, comment, status, submitted))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO performance_reviews
               (employee_id, reviewer_id, reviewer_email, period, rating, strengths, improvements, comments, status, submitted_at)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            rows,
        )
    conn.commit()
    print(f"  ✓ performance_reviews — inserted {len(rows)} rows")


def seed_training_records(conn: psycopg.Connection, emp_ids: list[int], n: int = 100) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM training_records")
        if cur.fetchone()[0] >= n:
            print(f"  ✓ training_records — already has enough rows, skipping")
            return

    rows = []
    for i in range(n):
        emp_id    = emp_ids[i % len(emp_ids)]
        title     = TRAINING_TITLES[i % len(TRAINING_TITLES)]
        provider  = random.choice(TRAINING_PROVIDERS)
        t_type    = random.choice(TRAINING_TYPES)
        hours     = round(random.uniform(2.0, 40.0), 1)
        status    = random.choice(TRAINING_STATUSES)
        completed = rand_past_date(365) if status == "completed" else None
        rows.append((emp_id, title, provider, t_type, hours, status, completed))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO training_records
               (employee_id, title, provider, training_type, hours, status, completed_at)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            rows,
        )
    conn.commit()
    print(f"  ✓ training_records — inserted {len(rows)} rows")


def seed_competencies(conn: psycopg.Connection) -> list[int]:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM competencies")
        if cur.fetchone()[0] >= len(COMPETENCY_DATA):
            print(f"  ✓ competencies — already has enough rows, skipping")
            cur.execute("SELECT id FROM competencies ORDER BY id")
            return [r[0] for r in cur.fetchall()]

    descriptions = {
        "Technical":    "Proficiency in technical tools, languages, and engineering practices.",
        "Leadership":   "Ability to guide teams, make decisions, and drive organizational goals.",
        "Soft Skills":  "Interpersonal and self-management abilities essential for collaboration.",
        "Business":     "Understanding of business processes, markets, and strategic objectives.",
    }
    rows = [(name, cat, descriptions.get(cat, "")) for name, cat in COMPETENCY_DATA]

    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO competencies (name, category, description) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
            rows,
        )
    conn.commit()

    with conn.cursor() as cur:
        cur.execute("SELECT id FROM competencies ORDER BY id")
        ids = [r[0] for r in cur.fetchall()]

    print(f"  ✓ competencies — inserted {len(rows)} rows (total: {len(ids)})")
    return ids


def seed_employee_competencies(conn: psycopg.Connection, emp_ids: list[int], comp_ids: list[int], n: int = 100) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM employee_competencies")
        if cur.fetchone()[0] >= n:
            print(f"  ✓ employee_competencies — already has enough rows, skipping")
            return

    rows = []
    used = set()
    attempts = 0
    while len(rows) < n and attempts < n * 10:
        attempts += 1
        emp_id  = random.choice(emp_ids)
        comp_id = random.choice(comp_ids)
        if (emp_id, comp_id) in used:
            continue
        used.add((emp_id, comp_id))
        current = random.randint(1, 4)
        target  = random.randint(current, 5)
        notes   = random.choice(["Progressing well", "Needs focused practice", "Ready for next level", "On track", "Requires coaching", ""])
        rows.append((emp_id, comp_id, current, target, notes))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO employee_competencies
               (employee_id, competency_id, current_level, target_level, notes)
               VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            rows,
        )
    conn.commit()
    print(f"  ✓ employee_competencies — inserted {len(rows)} rows")


def seed_development_plans(conn: psycopg.Connection, emp_ids: list[int], n: int = 100) -> list[int]:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM development_plans")
        if cur.fetchone()[0] >= n:
            print(f"  ✓ development_plans — already has enough rows, skipping")
            cur.execute("SELECT id FROM development_plans ORDER BY id LIMIT %s", (n,))
            return [r[0] for r in cur.fetchall()]

    statuses = ["active", "active", "active", "completed", "on_hold"]
    rows = []
    for i in range(n):
        emp_id  = emp_ids[i % len(emp_ids)]
        title   = PLAN_TITLES[i % len(PLAN_TITLES)]
        desc    = f"A focused 6-month plan to help {FIRST_NAMES[i % len(FIRST_NAMES)]} develop skills in {title.lower()}."
        t_date  = rand_future_date(540)
        status  = random.choice(statuses)
        mgr_idx = (i + 5) % len(emp_ids)
        fn = FIRST_NAMES[mgr_idx % len(FIRST_NAMES)]
        ln = LAST_NAMES[mgr_idx % len(LAST_NAMES)]
        created_by = f"{fn.lower()}.{ln.lower()}.emp{mgr_idx}@acmecorp.example"
        rows.append((emp_id, title, desc, t_date.isoformat(), status, created_by))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO development_plans
               (employee_id, title, description, target_date, status, created_by)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            rows,
        )
    conn.commit()

    with conn.cursor() as cur:
        cur.execute("SELECT id FROM development_plans ORDER BY id LIMIT %s", (n,))
        ids = [r[0] for r in cur.fetchall()]

    print(f"  ✓ development_plans — inserted {len(rows)} rows (total: {len(ids)})")
    return ids


def seed_goals(conn: psycopg.Connection, plan_ids: list[int], emp_ids: list[int], n: int = 100) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM goals")
        if cur.fetchone()[0] >= n:
            print(f"  ✓ goals — already has enough rows, skipping")
            return

    # fetch plan→employee mapping
    with conn.cursor() as cur:
        cur.execute("SELECT id, employee_id FROM development_plans WHERE id = ANY(%s)", (plan_ids,))
        plan_emp = {r[0]: r[1] for r in cur.fetchall()}

    goal_statuses = ["in_progress","in_progress","completed","not_started","blocked"]
    rows = []
    for i in range(n):
        plan_id = plan_ids[i % len(plan_ids)]
        emp_id  = plan_emp.get(plan_id, emp_ids[i % len(emp_ids)])
        title   = GOAL_TITLES[i % len(GOAL_TITLES)]
        desc    = f"Goal: {title}. This supports the overall development plan and aligns with team OKRs."
        t_date  = rand_future_date(365)
        progress = random.randint(0, 100)
        status  = random.choice(goal_statuses)
        if status == "completed":
            progress = 100
        elif status == "not_started":
            progress = 0
        rows.append((plan_id, emp_id, title, desc, t_date.isoformat(), progress, status))

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO goals
               (plan_id, employee_id, title, description, target_date, progress, status)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            rows,
        )
    conn.commit()
    print(f"  ✓ goals — inserted {len(rows)} rows")


# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("Connecting to PostgreSQL...")
    with psycopg.connect(DSN) as conn:
        print("Connected.\n")

        print("Creating tables...")
        create_tables(conn)
        print()

        print("Seeding users (100)...")
        user_ids = seed_users(conn, 100)
        print()

        print("Seeding employees (100)...")
        emp_ids = seed_employees(conn, user_ids, 100)
        print()

        print("Seeding performance_reviews (100)...")
        seed_performance_reviews(conn, emp_ids, 100)
        print()

        print("Seeding training_records (100)...")
        seed_training_records(conn, emp_ids, 100)
        print()

        print("Seeding competencies (30)...")
        comp_ids = seed_competencies(conn)
        print()

        print("Seeding employee_competencies (100)...")
        seed_employee_competencies(conn, emp_ids, comp_ids, 100)
        print()

        print("Seeding development_plans (100)...")
        plan_ids = seed_development_plans(conn, emp_ids, 100)
        print()

        print("Seeding goals (100)...")
        seed_goals(conn, plan_ids, emp_ids, 100)
        print()

    print("=" * 50)
    print("Seed complete!")
    print("=" * 50)


if __name__ == "__main__":
    main()
