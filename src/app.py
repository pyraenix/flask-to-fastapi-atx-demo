"""Todo API — Flask application."""

from flask import Flask, jsonify, request, abort
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# In-memory store
todos = []
next_id = 1


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/todos", methods=["GET"])
def list_todos():
    """List all todos, optionally filtered by status."""
    status = request.args.get("status")
    if status:
        filtered = [t for t in todos if t["status"] == status]
        return jsonify(filtered)
    return jsonify(todos)


@app.route("/api/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id):
    """Get a single todo by ID."""
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        abort(404, description="Todo not found")
    return jsonify(todo)


@app.route("/api/todos", methods=["POST"])
def create_todo():
    """Create a new todo."""
    global next_id
    data = request.get_json()

    if not data or not data.get("title"):
        abort(400, description="Title is required")

    todo = {
        "id": next_id,
        "title": data["title"],
        "description": data.get("description", ""),
        "status": "pending",
        "priority": data.get("priority", "medium"),
    }
    next_id += 1
    todos.append(todo)
    return jsonify(todo), 201


@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    """Update a todo."""
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        abort(404, description="Todo not found")

    data = request.get_json()
    if data.get("title"):
        todo["title"] = data["title"]
    if data.get("description") is not None:
        todo["description"] = data["description"]
    if data.get("status"):
        if data["status"] not in ("pending", "in_progress", "done"):
            abort(400, description="Invalid status")
        todo["status"] = data["status"]
    if data.get("priority"):
        if data["priority"] not in ("low", "medium", "high"):
            abort(400, description="Invalid priority")
        todo["priority"] = data["priority"]

    return jsonify(todo)


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    """Delete a todo."""
    global todos
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        abort(404, description="Todo not found")
    todos = [t for t in todos if t["id"] != todo_id]
    return "", 204


@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e.description)}), 400


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": str(e.description)}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
