# Complete API Usage Guide - Step by Step

This guide walks you through setting up and using the To-Do List API from scratch, starting with Docker and Poetry.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Step 1: Setup with Docker & Poetry](#step-1-setup-with-docker--poetry)
3. [Step 2: Start the API Server](#step-2-start-the-api-server)
4. [Step 3: Explore the API Documentation](#step-3-explore-the-api-documentation)
5. [Step 4: API Endpoints Overview](#step-4-api-endpoints-overview)
6. [Step 5: Making API Requests](#step-5-making-api-requests)
7. [Complete Workflow Examples](#complete-workflow-examples)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, ensure you have:
- **Docker** (version 20.10+) - [Install Docker](https://docs.docker.com/get-docker/)
- **Poetry** (version 1.4+) - [Install Poetry](https://python-poetry.org/docs/#installation)
- **Python** (3.8+) - Usually comes with Poetry
- **curl** or **Postman** for making HTTP requests (or use the Swagger UI)

Verify installations:
```bash
docker --version
poetry --version
python --version
```

---

## Step 1: Setup with Docker & Poetry

### 1.1 Clone or Navigate to the Project

```bash
cd c:\Users\Sadegh\Desktop\sds\ToDoList_App
```

Or if cloning:
```bash
git clone <repository-url>
cd ToDoList_App
```

### 1.2 Create Environment Configuration File

Create a `.env` file in the project root with database credentials:

**Windows (PowerShell):**
```powershell
@'
DB_USER=todo_user
DB_PASSWORD=todo_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=todo_db
MAX_NUMBER_OF_PROJECTS=10
'@ | Out-File -FilePath .env -Encoding UTF8
```

**macOS/Linux (Bash):**
```bash
cat > .env << 'EOF'
DB_USER=todo_user
DB_PASSWORD=todo_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=todo_db
MAX_NUMBER_OF_PROJECTS=10
EOF
```

### 1.3 Start the PostgreSQL Database with Docker

This starts a PostgreSQL container with the credentials from `.env`:

```bash
docker-compose up -d
```

Output should show:
```
[+] Running 2/2
 ✓ Network toodolist_app_default  Created
 ✓ Container todo-app-postgres    Started
```

**Verify the database is running:**
```bash
docker ps
```

You should see `todo-app-postgres` in the list with status "Up".

### 1.4 Install Python Dependencies with Poetry

```bash
poetry install
```

This installs all dependencies specified in `pyproject.toml`, including:
- FastAPI (web framework)
- SQLAlchemy (ORM)
- psycopg2 (PostgreSQL driver)
- Alembic (database migrations)
- Uvicorn (ASGI server)

### 1.5 Run Database Migrations

Initialize the database schema:

```bash
poetry run alembic -c alembic/alembic.ini upgrade head
```

This creates the `projects` and `tasks` tables in PostgreSQL.

**Verify migration success:**
```bash
docker exec todo-app-postgres psql -U todo_user -d todo_db -c "\dt"
```

You should see tables: `projects`, `tasks`, and `alembic_version`.

---

## Step 2: Start the API Server

### 2.1 Run the FastAPI Server

```bash
poetry run uvicorn todo_app.app.main:app --host 0.0.0.0 --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

**For development with auto-reload** (recommended during development):
The `--reload` flag automatically restarts the server when you change code.

**For production** (without auto-reload):
```bash
poetry run uvicorn todo_app.app.main:app --host 0.0.0.0 --port 8000
```

### 2.2 Verify the Server is Running

Open a new terminal/PowerShell and test:

```bash
curl http://localhost:8000/docs
```

Or simply navigate to `http://localhost:8000/docs` in your browser.

---

## Step 3: Explore the API Documentation

### 3.1 Swagger UI (Interactive Documentation)

Open your browser and go to:
```
http://localhost:8000/docs
```

You'll see an interactive Swagger UI with:
- **All available endpoints** grouped by tags (projects, tasks, users)
- **Request/response examples** with realistic data
- **"Try it out" button** to test endpoints directly
- **Status codes** documented for each endpoint
- **Parameter descriptions** explaining what each field does

### 3.2 ReDoc (Alternative Documentation)

For a cleaner, reading-focused documentation:
```
http://localhost:8000/redoc
```

### 3.3 OpenAPI JSON Schema

For programmatic access to the API schema:
```
http://localhost:8000/openapi.json
```

---

## Step 4: API Endpoints Overview

The API is organized into **3 main resource groups**:

### Projects (Create, Read, Update, Delete projects)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/projects` | Create a new project |
| GET | `/api/v1/projects` | List all projects with search & pagination |
| GET | `/api/v1/projects/{project_id}` | Get specific project details |
| PATCH | `/api/v1/projects/{project_id}` | Update project name/description |
| DELETE | `/api/v1/projects/{project_id}` | Delete a project and all its tasks |

### Tasks (Manage tasks within projects)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/projects/{project_id}/tasks` | Create a new task |
| GET | `/api/v1/projects/{project_id}/tasks` | List tasks with filtering & pagination |
| GET | `/api/v1/projects/{project_id}/tasks/{task_id}` | Get specific task details |
| PATCH | `/api/v1/projects/{project_id}/tasks/{task_id}` | Update task details |
| DELETE | `/api/v1/projects/{project_id}/tasks/{task_id}` | Delete a task |

### Utility Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/tasks/autoclose` | Auto-close overdue tasks across all projects |

### Users (Future feature - partially implemented)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/users` | Create a user account |
| GET | `/api/v1/users` | List all users |
| GET | `/api/v1/users/{user_id}` | Get user by ID |
| PATCH | `/api/v1/users/{user_id}` | Update user profile |
| DELETE | `/api/v1/users/{user_id}` | Delete user |

---

## Step 5: Making API Requests

### 5.1 Using Swagger UI (Easiest for Testing)

1. Open `http://localhost:8000/docs`
2. Click on any endpoint to expand it
3. Click "Try it out" button
4. Enter values for required fields
5. Click "Execute"
6. See the response with status code

### 5.2 Using curl (Command Line)

**Create a Project:**
```bash
curl -X POST "http://localhost:8000/api/v1/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Q1 Planning",
    "description": "All Q1 2025 tasks"
  }'
```

Response (201 Created):
```json
{
  "id": 1,
  "name": "Q1 Planning",
  "description": "All Q1 2025 tasks",
  "created_at": "2025-01-15T10:30:00",
  "updated_at": "2025-01-15T10:30:00",
  "task_count": 0
}
```

**List All Projects:**
```bash
curl "http://localhost:8000/api/v1/projects"
```

**Get Specific Project:**
```bash
curl "http://localhost:8000/api/v1/projects/1"
```

**Create a Task (replace `{project_id}` with actual ID):**
```bash
curl -X POST "http://localhost:8000/api/v1/projects/1/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project report",
    "description": "Finalize Q1 reports",
    "due_date": "2025-02-15T17:00:00",
    "done": false
  }'
```

Response (201 Created):
```json
{
  "id": 1,
  "title": "Complete project report",
  "description": "Finalize Q1 reports",
  "done": false,
  "due_date": "2025-02-15T17:00:00",
  "project_id": 1,
  "created_at": "2025-01-15T10:30:00",
  "updated_at": "2025-01-15T10:30:00"
}
```

**List Tasks in a Project:**
```bash
curl "http://localhost:8000/api/v1/projects/1/tasks"
```

**Update a Task:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/projects/1/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{
    "done": true
  }'
```

**Delete a Task:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/projects/1/tasks/1"
```

Response (204 No Content - empty response with success status)

**Delete a Project:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/projects/1"
```

### 5.3 Using Postman (GUI Tool)

1. **Download & Install** [Postman](https://www.postman.com/downloads/)

2. **Import API Collection** (Optional):
   - Open Postman
   - Click "Import"
   - Enter: `http://localhost:8000/openapi.json`
   - Click "Import"

3. **Create a Request**:
   - Click "+" to create new request
   - Method: `POST`
   - URL: `http://localhost:8000/api/v1/projects`
   - Headers tab: Add `Content-Type: application/json`
   - Body tab → Raw → Select "JSON"
   - Paste:
     ```json
     {
       "name": "My First Project",
       "description": "Testing the API"
     }
     ```
   - Click "Send"

4. **Save the Request**:
   - Click "Save"
   - Name: "Create Project"
   - Create Collection: "To-Do API"
   - Save

---

## Complete Workflow Examples

### Example 1: Create a Project and Add Tasks

**Step 1: Create a Project**
```bash
curl -X POST "http://localhost:8000/api/v1/projects" \
  -H "Content-Type: application/json" \
  -d '{"name": "Website Redesign", "description": "2025 website refresh"}'
```
Saves the returned `id` (e.g., `1`)

**Step 2: Create First Task**
```bash
curl -X POST "http://localhost:8000/api/v1/projects/1/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Design homepage mockup",
    "description": "Create 3 homepage layout options",
    "due_date": "2025-02-01T18:00:00",
    "done": false
  }'
```

**Step 3: Create Second Task**
```bash
curl -X POST "http://localhost:8000/api/v1/projects/1/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Develop responsive components",
    "description": "Build React components for desktop and mobile",
    "due_date": "2025-02-28T18:00:00",
    "done": false
  }'
```

**Step 4: List All Tasks**
```bash
curl "http://localhost:8000/api/v1/projects/1/tasks"
```

**Step 5: Mark Task as Complete**
```bash
curl -X PATCH "http://localhost:8000/api/v1/projects/1/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{"done": true}'
```

**Step 6: View Project with Updated Task Count**
```bash
curl "http://localhost:8000/api/v1/projects/1"
```

---

### Example 2: Search and Filter Tasks

**List tasks with pagination:**
```bash
# Get first 5 tasks
curl "http://localhost:8000/api/v1/projects/1/tasks?limit=5&offset=0"

# Get next 5 tasks (skip first 5)
curl "http://localhost:8000/api/v1/projects/1/tasks?limit=5&offset=5"
```

**Search tasks by title/description:**
```bash
curl "http://localhost:8000/api/v1/projects/1/tasks?q=homepage"
```

**Filter by status (done/not done):**
```bash
curl "http://localhost:8000/api/v1/projects/1/tasks?status=done"
```

---

### Example 3: Bulk Auto-Close Overdue Tasks

**Automatically close all overdue tasks:**
```bash
curl -X POST "http://localhost:8000/api/v1/tasks/autoclose"
```

Response:
```json
{
  "closed": 3
}
```
This means 3 tasks with `due_date` in the past were marked as done.

---

## Troubleshooting

### Issue: Connection refused on `localhost:8000`

**Solution:**
1. Check if API server is running: `poetry run uvicorn todo_app.app.main:app --host 0.0.0.0 --port 8000`
2. Check if port 8000 is in use:
   - **Windows (PowerShell)**: `netstat -ano | findstr :8000`
   - **macOS/Linux**: `lsof -i :8000`
3. If in use, either kill the process or run on different port: `--port 8001`

### Issue: Database connection error

**Solution:**
1. Check if PostgreSQL container is running: `docker ps`
2. If not running, start it: `docker-compose up -d`
3. Check logs: `docker-compose logs postgres`
4. Verify credentials in `.env` match `docker-compose.yml`

### Issue: Migrations didn't run / Tables don't exist

**Solution:**
```bash
# Re-run migrations
poetry run alembic -c alembic/alembic.ini upgrade head

# Verify tables were created
docker exec todo-app-postgres psql -U todo_user -d todo_db -c "\dt"
```

### Issue: 404 Not Found errors

**Possible causes:**
- Using wrong project_id or task_id (doesn't exist)
- Typo in endpoint URL
- Endpoint requires authentication (user management endpoints)

**Solution:**
1. Check Swagger UI to see exact endpoint paths
2. Verify IDs exist: `curl "http://localhost:8000/api/v1/projects"`
3. Use copy-paste from Swagger UI to avoid typos

### Issue: 422 Unprocessable Entity (validation error)

**Possible causes:**
- Missing required field
- Wrong data type
- Field value violates constraints (e.g., title too short)

**Solution:**
Check response message for details. Example:
```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Next Steps

Once you're familiar with the basic API:

1. **Add Authentication**: Implement JWT tokens for user-based access control
2. **Use a Client Library**: Use `requests` in Python or `axios` in JavaScript
3. **Schedule Autoclose**: Set up a cron job to run `POST /tasks/autoclose` periodically
4. **Build a Frontend**: Create a web UI using React, Vue, or similar framework
5. **Deploy**: Use Docker Compose in production with proper environment variables

---

## Quick Reference - Common Commands

```bash
# Setup
docker-compose up -d
poetry install
poetry run alembic -c alembic/alembic.ini upgrade head

# Development
poetry run uvicorn todo_app.app.main:app --host 0.0.0.0 --port 8000 --reload

# Cleanup
docker-compose down  # Stop containers
docker-compose down -v  # Stop containers and delete data

# Logs
docker-compose logs postgres
poetry run uvicorn ... (shows API logs inline)
```

---

## API Response Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK - Request succeeded | GET /projects returns list |
| 201 | Created - Resource created | POST /projects returns new project |
| 204 | No Content - Success, no body | DELETE /projects/1 success |
| 400 | Bad Request - Validation error | POST /projects with missing name |
| 404 | Not Found - Resource doesn't exist | GET /projects/999 |
| 409 | Conflict - Business logic error | POST duplicate project name |
| 500 | Server Error - Unexpected issue | Database connection failure |

---

**Now you're ready to use the To-Do List API!** Start with the Swagger UI at `http://localhost:8000/docs` to explore endpoints interactively.
