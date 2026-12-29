# Tiny Flask Web Starter

A small Flask starter for mostly static sites. `backend.py` contains the app and its routes. Put Jinja pages in `frontend/templates/`, and CSS, JavaScript, images, and video in `frontend/static/`.

## Run locally

From the project root on macOS or Linux:

```bash
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m flask --app backend:APP run --debug --port 8000
```

On Windows, use `py -m venv venv` to create the environment and `venv/Scripts/python.exe` for the next two commands.

Open [localhost:8000](http://localhost:8000). After installing Flask, you can also run **Tasks: Run Task → Run server in debug mode** in VS Code.

## Add a page

Add a template that extends `shared/base.html` and render it from a route in `backend.py`. Link static files with `url_for('static', filename='…')`, using a path relative to `frontend/static/`, such as `scripts/main.js`.
