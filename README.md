# Flask Web Starter

A Flask app with a Jinja layout, static CSS, a SQLite transaction helper, and local logging.

## Run locally

From the repository root on macOS or Linux, create a virtual environment and run the development server.

```bash
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m flask --app src.backend.application:APP run --debug --port 8000
```

On Windows, create the environment with `py -m venv venv` and use `venv\Scripts\python.exe` for the next two commands.

Open [localhost:8000](http://localhost:8000). After installing dependencies, you can also open the repository root in VS Code and run **Tasks: Run Task → Run server in debug mode**.

## Project layout

- `src/backend/` contains the Flask app, routes, logging setup, and SQLite helper.
- `src/frontend/templates/` contains Jinja pages and their shared layouts.
- `src/frontend/static/` contains CSS, images, scripts, and video served by Flask.
- `tests/` is where project tests go.

## Configuration

The starter page runs without configuration. When you add sessions or use `flash()`, set `SECRET_KEY` to a random secret in a local `.env` file or in your deployment environment. Git ignores `.env` and `instance/`.

## SQLite

Create a wrapper for each operation that needs SQLite. This example creates a table and inserts a row in one transaction.

```python
from pathlib import Path

from src.backend.application import APP
from src.backend.database.db import DataBase

db_path = Path(APP.instance_path) / "app.sqlite3"
with DataBase(db_path) as db:
    db.custom_query("CREATE TABLE IF NOT EXISTS notes (body TEXT NOT NULL)")
    db.custom_query("INSERT INTO notes (body) VALUES (?)", ("Hello, SQLite",))
```

The block commits on success and rolls back if an exception leaves it. Handle database exceptions outside the block and read any cursor results while still inside it.

## Logging

Use `logging.getLogger(__name__)` in your modules. The app writes logs to `instance/logs/app.log`. The file rotates daily and keeps up to seven rotated copies. With the default console handler, warnings and errors also appear in the terminal.

To enable optional Gmail error alerts, set `FLASK_STARTER_ALERT_FROM`, `FLASK_STARTER_ALERT_TO`, and `FLASK_STARTER_ALERT_APP_PASSWORD` in your environment or local `.env`. Alerts include the time, severity, and logger name. The application log has the full details.
