from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import Optional
from database import get_connection, init_db

init_db()

app = FastAPI(
    title="Task API",
    description="A simple in-memory CRUD API for managing tasks",
    version="1.0"
)

#tasks = [
#    {"id": 1, "title": "Configure DIST-I ACLs", "done": False},
#    {"id": 2, "title": "Make pizza", "done": True},
#    {"id": 3, "title": "Finish the thesis", "done": False}
#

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
def helath_check():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks", description="Returns the full list of tasks.")
def get_tasks():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/tasks/{task_id}", summary="Get a specific task", description="Returns one task by id, or 404 if it doesen't exist.")
def get_task(task_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return dict(row)

@app.post("/tasks", status_code=201, summary="Create a new task", description="Creates a new task with the given title, which is required and cannot be empty.")
def create_task(task: TaskCreate):
    if not task.title or not task.title.strip():
        raise HTTPException(status_code=400, detail="Title is required and cannot be empty")

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (task.title, 0)
    )
    conn.commit()
    new_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return dict(row)

@app.put("/tasks/{task_id}", summary="Update a task", description="Updates an existing task with the given title and/or done status.")
def update_task(task_id: int, task_update: TaskUpdate):
    for task in tasks:
        if task["id"] == task_id:
            if task_update.title is not None:
                if not task_update.title.strip():
                    raise HTTPException(status_code=400, detail="Title cannot be empty")
                task["title"] = task_update.title
            if task_update.done is not None:
                task["done"] = task_update.done
            if task_update.title is None and task_update.done is None:
                raise HTTPException(status_code=400, detail="Nothing to update")
            return task
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task", description="Deletes an existing task by id, unknown id returns 404.")
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")