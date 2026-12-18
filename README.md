# Online Quiz Master for Windows

A Windows quiz application with a local browser mode and an optional native WebView window. In source mode, Flask and SQLAlchemy store quiz records in `instance/quizmaster.db`. A packaged one-file EXE stores its database in your Windows profile. No cloud account is needed.

The attached images were used as visual inspiration for the purple palette, dashboard layout, and quiz flow. No sample records, subjects, questions, or answers were imported from them. The database starts empty; create subjects and quizzes in the app.

## First launch

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/windows/). During installation, select **Add python.exe to PATH**.
2. Open the project folder in File Explorer or VS Code.
3. Double-click `setup_windows.bat`. It creates a virtual environment, installs dependencies, and prompts you to create the first administrator account.
4. The desktop window opens. If Windows asks to install the Microsoft Edge WebView2 Runtime, accept that installation.

After setup, double-click `run_windows.bat` to open the app again. Sign in as the administrator, add subjects, and then create teacher and student accounts from the registration page.

From the admin dashboard, assign each teacher the subjects they may teach. Teachers can create quizzes only for assigned subjects. After updating an existing project, run `py -m flask --app app init-db` once to add the teacher-subject assignment table; this creates the missing table without deleting existing records.

## Run in a browser on localhost

From the project folder, open PowerShell and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py create_admin.py
py main.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. If you already created an administrator, `create_admin.py` will keep that account. The SQLite file appears at `instance/quizmaster.db`. To stop the local server, press **Ctrl+C** in PowerShell.

## Build a standalone EXE

After completing first launch, double-click `build_windows_exe.bat`. It creates `dist\OnlineQuizMaster.exe`. The build must run on Windows, and the target computer needs the Microsoft Edge WebView2 Runtime. Keep `dist\OnlineQuizMaster.exe` in a user-writable location because the app stores its database and secret key under `%APPDATA%\OnlineQuizMaster`.

## Data and roles

- **Admin:** manage people and subjects, and see platform activity.
- **Teacher:** create multiple-choice quizzes and review quiz activity.
- **Student:** take timed quizzes and review scores and answers.
- The initial database contains no example subjects, quizzes, or users other than the administrator you create during setup.
- The pass threshold is 50%.

## Project files

```text
app/
  __init__.py       Flask application factory and CLI commands
  extensions.py     SQLAlchemy and Flask-Login instances
  models.py         SQLAlchemy data models
  routes.py         Page routes and role checks
config.py           Local and environment-based configuration
create_admin.py     Initialize the local database and first admin
desktop.py          Native WebView launcher
main.py             Flask development-server entry point
static/css/         Styles
static/js/          Page interactions
templates/          Jinja pages
```

Windows helpers: `setup_windows.bat`, `run_windows.bat`, and `build_windows_exe.bat`.
