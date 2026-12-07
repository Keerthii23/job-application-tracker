# Job Application Tracker

Initial Flask application foundation for tracking job applications.

## Tech Stack

- Python & Flask (Application Factory pattern)
- Flask-SQLAlchemy & SQLite
- Flask-Login
- Flask-WTF (CSRF protection)
- Bootstrap 5
- Pytest

## Project Structure

```text
app/
  __init__.py
  models/
  routes/
  forms/
  templates/
    errors/
  static/
    css/
    js/
tests/
instance/
config.py
run.py
requirements.txt
.env.example
.gitignore
```

## Setup & Running

1. **Activate the virtual environment** (Windows PowerShell):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies** (if not already installed):
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```powershell
   Copy-Item .env.example .env
   ```
   Update `SECRET_KEY` in `.env` with a secure random value.

4. **Start the development server**:
   ```powershell
   python run.py
   ```
   The application will be available at `http://127.0.0.1:5000/`.

## Running Tests

```powershell
.\venv\Scripts\python.exe -m pytest
```
