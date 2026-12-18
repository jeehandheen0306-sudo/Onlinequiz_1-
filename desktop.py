"""Launch the local Flask app inside a native Windows WebView window."""
import os
from pathlib import Path
import secrets
import sys
import threading

from werkzeug.serving import make_server


def configure_local_storage():
    # Source runs use Flask's project-local instance database. A packaged
    # one-file EXE needs a persistent per-user location outside its temp folder.
    if not getattr(sys, "frozen", False):
        return

    app_folder = Path(os.environ.get("APPDATA", Path.home())) / "OnlineQuizMaster"
    app_folder.mkdir(parents=True, exist_ok=True)
    secret_file = app_folder / "secret.key"
    if not secret_file.exists():
        secret_file.write_text(secrets.token_urlsafe(48), encoding="utf-8")
    os.environ["SECRET_KEY"] = secret_file.read_text(encoding="utf-8").strip()
    os.environ["DATABASE_URL"] = "sqlite:///" + (app_folder / "quizmaster.db").as_posix()


def main():
    configure_local_storage()
    from app import create_app, db
    import webview

    app = create_app()
    with app.app_context():
        db.create_all()

    server = make_server("127.0.0.1", 0, app, threaded=True)
    url = f"http://127.0.0.1:{server.server_port}"
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    try:
        webview.create_window("Online Quiz Master", url, width=1440, height=920,
                              min_size=(900, 650), background_color="#ffffff")
        webview.start(gui="edgechromium", debug=False)
    finally:
        server.shutdown()
        server_thread.join(timeout=3)
        server.server_close()


if __name__ == "__main__":
    main()
