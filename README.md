# Microscope Specimen Size Calculator

This project implements the CSC 442 microscope specimen size calculator assignment.
It includes:

- `cli.py` — command-line interface for phase (a) and (b)
- `gui_app.py` — Python Tkinter GUI for phase (c)
- `web_app.py` — Flask web application for phase (d)
- `microscope_core.py` — shared calculation and SQLite database logic

## Setup

1. Install dependencies:

```powershell
cd "<path-to-project-folder>"
python -m pip install -r requirements.txt
```

2. Run the CLI version:

```powershell
python cli.py
```

3. Run the Python GUI version:

```powershell
python gui_app.py
```

4. Run the web application:

```powershell
python web_app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Deploying to Render

1. Create a repository on GitHub and push this project.
2. Connect the GitHub repository to Render.
3. Use the following settings:
   - Environment: `Python`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn web_app:app`
4. Set the `WEB_CONCURRENCY` environment variable if needed.

## Features

- User login by username
- Microscope type dropdown with predefined magnification factors
- Output unit dropdown with nm, µm, mm, cm, m
- Image upload in GUI and web app
- SQLite database records saved calculation history
- History view and delete functionality

## Notes

- The Python GUI files are retained in the project folder even when the web app is used.
- The database file `calculations.db` is created automatically.
