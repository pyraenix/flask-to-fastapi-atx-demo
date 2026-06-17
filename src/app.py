"""Todo API — FastAPI application."""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store
todos = []
next_id = 1


class TodoCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "medium"


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/todos")
def list_todos(status: Optional[str] = None):
    """List all todos, optionally filtered by status."""
    if status:
        filtered = [t for t in todos if t["status"] == status]
        return filtered
    return todos


@app.get("/api/todos/{todo_id}")
def get_todo(todo_id: int):
    """Get a single todo by ID."""
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@app.post("/api/todos", status_code=201)
def create_todo(data: TodoCreate):
    """Create a new todo."""
    global next_id

    if not data.title:
        raise HTTPException(status_code=400, detail="Title is required")

    todo = {
        "id": next_id,
        "title": data.title,
        "description": data.description,
        "status": "pending",
        "priority": data.priority,
    }
    next_id += 1
    todos.append(todo)
    return todo


@app.put("/api/todos/{todo_id}")
def update_todo(todo_id: int, data: TodoUpdate):
    """Update a todo."""
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    if data.title:
        todo["title"] = data.title
    if data.description is not None:
        todo["description"] = data.description
    if data.status:
        if data.status not in ("pending", "in_progress", "done"):
            raise HTTPException(status_code=400, detail="Invalid status")
        todo["status"] = data.status
    if data.priority:
        if data.priority not in ("low", "medium", "high"):
            raise HTTPException(status_code=400, detail="Invalid priority")
        todo["priority"] = data.priority

    return todo


@app.delete("/api/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    """Delete a todo."""
    global todos
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    todos = [t for t in todos if t["id"] != todo_id]
    return Response(status_code=204)


@app.exception_handler(400)
async def bad_request(request, exc):
    return JSONResponse(status_code=400, content={"error": exc.detail})


@app.exception_handler(404)
async def not_found(request, exc):
    return JSONResponse(status_code=404, content={"error": exc.detail})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", reload=True, port=5000)
