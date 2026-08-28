# Task API

A CRUD API for managing tasks, built with FastAPI and backed by a PostgreSQL database running in Docker. This project was created as part of the FlyRank Internship, Backend Track:
- Week 1, A1 — build the API (in-memory storage)
- Week 1, A2 — connect it to SQLite
- Week 1, A3 (this) — containerize a real PostgreSQL database with Docker and run the whole stack with one command

## Running the stack

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Podman) installed and running.

Clone the repository and navigate into the project directory:

```bash
git clone https://github.com/vildana19/CRUD-API-todo-api.git
cd CRUD-API-todo-api
```

Copy the example environment file:

```bash
cp .env.example .env
```

Start the whole stack (API + Postgres) with a single command:

```bash
docker compose up
```

Once running, open:

- http://127.0.0.1:8000
- http://127.0.0.1:8000/docs (Swagger UI)

On first run, the `tasks` table and 3 example tasks are created automatically in the Postgres database.

**Note:** the `db` service has a healthcheck (`pg_isready`), and the `api` service waits for the database to be healthy before starting (`depends_on.condition: service_healthy`). Without this, the API container can start and try to connect before Postgres has finished initializing, causing a connection error.

### Environment variables

See `.env.example` for the required variable:

DATABASE_URL=postgres://postgres:dev@localhost:5432/tasks


Inside Docker Compose, the API connects to the database using the service name `db` instead of `localhost` (set automatically in `compose.yaml`).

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
curl.exe -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "@body.json"

HTTP/1.1 201 Created
date: Fri, 28 Aug 2026 08:09:04 GMT
server: uvicorn
content-length: 43
content-type: application/json

{"id":5,"title":"Test task 2","done":false}
```

> **Windows PowerShell note:** `curl.exe` has trouble with escaped quotation marks when using `-d` directly with inline JSON. The most reliable approach is to save the JSON body into a file (e.g. `body.json`) and reference it with `-d "@body.json"`.

---

## Swagger UI

![Swagger UI](swagger-screenshot.png)

---

## Database

This project uses **PostgreSQL** running in a Docker container, replacing the SQLite file used in A2.

- **Why Postgres in Docker:** it's a real database server — the same engine used in production — without installing anything directly on the host machine. The container behaves identically on any machine.
- **Persistence:** a named Docker volume (`taskdata`) stores the database files outside the container, so data survives `docker compose down` followed by `docker compose up`.
- **Connection:** the API connects using the `DATABASE_URL` environment variable, loaded from `.env` (git-ignored). Never hardcoded.
- **Queries:** all database queries use parameterized placeholders (`%s`) to prevent SQL injection.

### Example SQL query

Ran via `psql` inside the container:
```sql
SELECT * FROM tasks;
```

id | title | done
----+-----------------------+------
1 | Configure DIST-I ACLs | f
2 | Make pizza | t
3 | Finish the thesis | f
(3 rows)


### Database screenshot

![Database screenshot](database-screenshot.png)

---

## Local development (without Docker Compose)

For running Postgres standalone during development (used before the full stack was containerized):

```bash
docker run --name taskdb -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=tasks -p 5432:5432 -v taskdata:/var/lib/postgresql/data -d postgres:17
```

---

## Notes

- Data is persisted in PostgreSQL, running in a Docker container with a named volume — tasks survive both server restarts and full stack restarts (`docker compose down` / `up`).
- All database queries use parameterized placeholders (`%s`) to prevent SQL injection.
- Secrets (database password) live in `.env`, which is git-ignored; `.env.example` documents the required keys.
- Built with **Python 3**, **FastAPI**, **psycopg**, and **Docker Compose**.
- Same API across three storage engines (in-memory → SQLite → Postgres) — proving storage is just an implementation detail behind a stable interface.