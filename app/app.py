"""Student Task Tracker: a small web app used to demonstrate the CI/CD pipeline."""
import os

from flask import Flask, jsonify, render_template_string, request

PAGE = """<!doctype html>
<title>Student Task Tracker</title>
<style>
  body{font-family:Arial,sans-serif;max-width:600px;margin:40px auto;padding:0 16px}
  .badge{background:#1d4ed8;color:#fff;padding:4px 10px;border-radius:12px}
  input{padding:8px;width:70%} button{padding:8px 14px}
</style>
<h1>Student Task Tracker</h1>
<p><span class="badge">Version {{ version }}</span></p>
<form method="post" action="/add">
  <input name="title" placeholder="New task" required>
  <button>Add</button>
</form>
<ul>{% for task in tasks %}<li>{{ task }}</li>{% endfor %}</ul>
"""


def create_app():
    app = Flask(__name__)
    tasks = ["Finish DevOps report", "Prepare for viva"]

    def version():
        return os.getenv("APP_VERSION", "dev")

    @app.get("/")
    def home():
        return render_template_string(PAGE, tasks=tasks, version=version())

    @app.post("/add")
    def add_from_form():
        title = request.form.get("title", "").strip()
        if title:
            tasks.append(title)
        return home()

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(tasks=tasks)

    @app.post("/api/tasks")
    def add_task():
        data = request.get_json(silent=True)
        title = data.get("title") if isinstance(data, dict) else None
        if not isinstance(title, str) or not title.strip():
            return jsonify(error="title is required"), 400
        tasks.append(title.strip())
        return jsonify(title=title.strip()), 201

    @app.get("/health")
    def health():
        # SIMULATE_FAILURE=true lets us demonstrate a bad release and rollback.
        if os.getenv("SIMULATE_FAILURE", "false").lower() == "true":
            return jsonify(status="unhealthy", version=version()), 500
        return jsonify(status="healthy", version=version())

    return app


app = create_app()
