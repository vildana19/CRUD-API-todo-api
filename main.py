from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import Optional
from database import get_connection, init_db

init_db()

app = FastAPI(
    title="Task API",
    description="A simple CRUD API for managing tasks",
    version="1.0"
)

class TaskCreate(BaseModel):
    title: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

@app.get("/", summary="API info", description="Returns basic information about the API, including its name, version, and available endpoints.")
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

@app.get("/health", summary="Health check", description="Returns the server status used to check whether the server is alive.")
def health_check():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks", description="Returns the full list of tasks.")
def get_tasks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks")
    rows = cursor.fetchall()
    conn.close()
    return rows

@app.get("/tasks/{task_id}", summary="Get a specific task", description="Returns one task by id, or 404 if it doesn't exist.")
def get_task(task_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return row

@app.post("/tasks", status_code=201, summary="Create a new task", description="Creates a new task with the given title, which is required and cannot be empty.")
def create_task(task: TaskCreate):
    if not task.title or not task.title.strip():
        raise HTTPException(status_code=400, detail="Title is required and cannot be empty")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING *",
        (task.title, False)
    )
    new_row = cursor.fetchone()
    conn.commit()
    conn.close()
    return new_row

@app.put("/tasks/{task_id}", summary="Update a task", description="Updates an existing task with the given title and/or done status.")
def update_task(task_id: int, task_update: TaskUpdate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
    row = cursor.fetchone()

    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    if task_update.title is None and task_update.done is None:
        conn.close()
        raise HTTPException(status_code=400, detail="Nothing to update")

    new_title = row["title"]
    new_done = row["done"]

    if task_update.title is not None:
        if not task_update.title.strip():
            conn.close()
            raise HTTPException(status_code=400, detail="Title cannot be empty")
        new_title = task_update.title

    if task_update.done is not None:
        new_done = task_update.done

    cursor.execute(
        "UPDATE tasks SET title = %s, done = %s WHERE id = %s RETURNING *",
        (new_title, new_done, task_id)
    )
    updated_row = cursor.fetchone()
    conn.commit()
    conn.close()
    return updated_row


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task", description="Deletes an existing task by id, unknown id returns 404.")
def delete_task(task_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
    row = cursor.fetchone()

    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    conn.close()
    return Response(status_code=204)