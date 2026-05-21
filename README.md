# TaskFlow — Task Manager Web Application

A full-stack task management web app built with **Flask**, **SQLite**, and **Tailwind CSS**.

---

## Quick Start

### Local (without Docker)
```bash
# 1. Clone the repo
git clone https://github.com/your-username/taskflow.git
cd taskflow

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python run.py
# → Open http://localhost:5000
```

### With Docker
```bash
docker-compose up --build
# → Open http://localhost:5000
```

---

## Tech Stack

| Layer      | Technology                      |
|------------|---------------------------------|
| Backend    | Python 3.11, Flask 3.0          |
| ORM        | Flask-SQLAlchemy                |
| Database   | SQLite (via SQLAlchemy)         |
| Frontend   | Jinja2 Templates + Tailwind CSS |
| Auth       | Werkzeug password hashing       |
| Sessions   | Flask server-side sessions      |
| Deploy     | Docker + Gunicorn               |

---

## API Endpoints

| Method | Route                       | Description                  |
|--------|-----------------------------|------------------------------|
| GET    | `/`                         | Redirect (login or dashboard)|
| GET    | `/login`                    | Login page                   |
| POST   | `/login`                    | Authenticate user            |
| GET    | `/register`                 | Register page                |
| POST   | `/register`                 | Create new account           |
| GET    | `/logout`                   | Clear session                |
| GET    | `/tasks/dashboard`          | Main dashboard + filters     |
| POST   | `/tasks/create`             | Create a new task            |
| POST   | `/tasks/update/<id>`        | Update task details          |
| POST   | `/tasks/delete/<id>`        | Delete a task                |
| POST   | `/tasks/toggle/<id>`        | Toggle task status (AJAX)    |
| GET    | `/categories/`              | View all categories          |
| POST   | `/categories/`              | Create a new category        |
| POST   | `/categories/delete/<id>`   | Delete a category            |

---

## ERD — Entity Relationship Diagram
> Draw this in Miro / Draw.io using the description below.

### Entities & Attributes

**USERS**
- PK: id (INT, AUTO)
- username (VARCHAR 80, UNIQUE, NOT NULL)
- email (VARCHAR 120, UNIQUE, NOT NULL)
- password_hash (VARCHAR 256, NOT NULL)
- created_at (DATETIME)

**CATEGORIES**
- PK: id (INT, AUTO)
- name (VARCHAR 50, NOT NULL)
- color_code (VARCHAR 7, NOT NULL) — hex color e.g. #6366f1
- FK: user_id → USERS.id

**TASKS**
- PK: id (INT, AUTO)
- title (VARCHAR 120, NOT NULL)
- description (TEXT, NULLABLE)
- status (VARCHAR 20) — 'Pending' | 'In Progress' | 'Completed'
- priority (VARCHAR 10) — 'Low' | 'Medium' | 'High'
- due_date (DATE, NULLABLE)
- created_at (DATETIME)
- updated_at (DATETIME)
- FK: user_id → USERS.id
- FK: category_id → CATEGORIES.id (NULLABLE)

### Relationships

```
USERS (1) ──────────────< (M) TASKS
  │         "owns"
  │
USERS (1) ──────────────< (M) CATEGORIES
                "owns"

CATEGORIES (1) ─────────< (M) TASKS
               "classifies" (optional — category_id can be NULL)
```

**Cardinality summary:**
- One User → Many Tasks (1:N)
- One User → Many Categories (1:N)
- One Category → Many Tasks (1:N), but a Task can have NULL category

**Cascade rules:**
- Delete User → cascade delete all their Tasks and Categories
- Delete Category → set category_id = NULL on related Tasks (no data loss)

---

## DFD — Data Flow Diagram (Level 0 & Level 1)
> Draw this in Miro / Draw.io using the description below.

### Level 0 — Context Diagram

```
┌──────────┐    HTTP Requests     ┌─────────────────────┐    SQL Queries    ┌──────────┐
│          │ ─────────────────>   │                     │ ───────────────>  │          │
│   USER   │                      │    TASKFLOW SYSTEM  │                   │  SQLite  │
│ (Browser)│ <─────────────────   │                     │ <───────────────  │    DB    │
└──────────┘    HTML Responses    └─────────────────────┘    Result Sets    └──────────┘
```

### Level 1 — Decomposed DFD

**External Entity:** User (Browser)

**Processes:**
1. **P1 — Authentication Manager**
   - Inputs: username/password (from User)
   - Outputs: session token, flash message (to User)
   - Data store reads/writes: USERS table

2. **P2 — Task Manager**
   - Inputs: task form data, task_id (from User + Session)
   - Outputs: rendered dashboard HTML (to User)
   - Data store reads/writes: TASKS table, CATEGORIES table

3. **P3 — Category Manager**
   - Inputs: category form data, cat_id (from User + Session)
   - Outputs: rendered categories HTML (to User)
   - Data store reads/writes: CATEGORIES table, TASKS table (nullify on delete)

4. **P4 — Dashboard Renderer**
   - Inputs: filter params, search query (from User)
   - Outputs: filtered task list + stats (to User)
   - Data store reads: TASKS table, CATEGORIES table, USERS table

**Data Flows:**
```
User ──[Login credentials]──> P1 ──[Validate]──> D1:USERS
P1 ──[Session + Redirect]──> User

User ──[New Task Form]──> P2 ──[INSERT]──> D2:TASKS
User ──[Update/Delete]──> P2 ──[UPDATE/DELETE]──> D2:TASKS
P2 ──[Task list HTML]──> User

User ──[New Category]──> P3 ──[INSERT]──> D3:CATEGORIES
P3 ──[Categories HTML]──> User

User ──[Dashboard request + filters]──> P4
P4 ──[SELECT with filters]──> D2:TASKS + D3:CATEGORIES
P4 ──[Dashboard HTML + stats]──> User
```

---

## Project Structure

```
task_manager/
├── app/
│   ├── __init__.py        # App factory
│   ├── models.py          # DB models (User, Task, Category)
│   ├── routes/
│   │   ├── auth.py        # /login /register /logout
│   │   ├── tasks.py       # /tasks/*
│   │   └── categories.py  # /categories/*
│   └── templates/
│       ├── layout.html
│       ├── dashboard.html
│       ├── login.html
│       ├── register.html
│       └── categories.html
├── instance/tasks.db      # Auto-created SQLite DB
├── config.py
├── run.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Security Notes
- Passwords hashed with **Werkzeug PBKDF2-SHA256** (never stored plain)
- All task/category routes require an active **server-side session**
- All DB operations use **SQLAlchemy ORM** (no raw SQL → no injection)
- Docker runs as a **non-root user**
- `SECRET_KEY` should be randomized in production via environment variable
