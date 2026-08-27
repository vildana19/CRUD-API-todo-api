# Task API

A simple CRUD API for managing tasks, built with FastAPI and backed by a SQLite database. This project was created as part of the FlyRank Internship, Backend Track — Week 2 Assignment A1 (build the API) and Week 3 Assignment A2 (connect it to SQLite).

## Installattion

Clone the repository and navigate into the project directory:

```bash
git clone https://github.com/vildana19/CRUD-API-todo-api.git
cd CRUD-API-todo-api
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

### Windows (PowerShell)

```powershell
venv\Scripts\Activate.ps1
```

### Linux/macOS

```bash
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install "fastapi[standard]"
```

## Run the application

Start the development server with:

```bash
uvicorn main:app --reload
```

Once the server is running, open:

- http://127.0.0.1:8000
- http://127.0.0.1:8000/docs (Swagger UI)

On first run, the `tasks.db` database file, the `tasks` table, and 3 example tasks are created automatically.

---

## API Endpoints

| Method | Endpoint | Description |
| :----: | -------- | ----------- |
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/tasks` | Retrieve all tasks |
| GET | `/tasks/{id}` | Retrieve a task by ID |
| POST | `/tasks` | Create a new task |
| PUT | `/tasks/{id}` | Update an existing task |
| DELETE | `/tasks/{id}` | Delete a task |

### Response Codes

- **200** – Successful request
- **201** – Resource created
- **204** – Resource deleted successfully
- **400** – Invalid request body
- **404** – Task not found

---

## Example `curl -i` Output

```bash
curl.exe -i -X POST http://127.0.0.1:8000/tasks ^
  -H "Content-Type: application/json" ^
  -d "@body.json"

HTTP/1.1 201 Created
date: Fri, 17 Jul 2026 13:25:00 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

> **Windows PowerShell note:** `curl.exe` may have trouble with escaped quotation marks when using the `-d` option directly. The most reliable approach is to save the JSON body into a file (for example `body.json`) and reference it using `-d "@body.json"`, or use PowerShell's `Invoke-RestMethod` with single-quoted JSON instead.

---

## Swagger UI

![Swagger UI](swagger-screenshot.png)

---

## Database

This project uses SQLite (`tasks.db`) instead of an in-memory list to store tasks.

- **Why SQLite:** it's a single file, requires no separate server or installation, and — most importantly — data survives a server restart.
- **Where the database lives:** `tasks.db`, created automatically on first run. It is git-ignored, so a fresh clone always starts with a clean, empty database that gets seeded automatically.
- **How to run:**
```bash
  uvicorn main:app --reload
```
  On first run, the `tasks` table and 3 example tasks are created automatically.

## Example SQL query (Stage 4)

Ran in DB Browser for SQLite:
```sql
SELECT COUNT(*) FROM tasks;
```
Returned: `3`

## Database screenshot

![Database screenshot](database-screenshot.png)

---

## Notes

- Data is persisted in a SQLite database (`tasks.db`), so tasks survive server restarts.
- All database queries use parameterized placeholders (`?`) to prevent SQL injection.
- Built with **Python 3** and **FastAPI**.
- The API follows the official FastAPI "First Steps" tutorial structure while implementing a complete CRUD interface for managing tasks, now backed by SQLite instead of an in-memory list.