import click
import os
from flask import Flask
from flask_login import LoginManager
from .extensions import db, login_manager
from .models import Answer, Attempt, Option, Question, Quiz, Subject, User
from config import Config


def create_app(test_config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    login_manager.init_app(app)
    from .routes import register_routes
    register_routes(app)

    @app.cli.command("init-db")
    def init_db():
        """Create database tables."""
        db.create_all()
        click.echo("Database tables are ready.")

    @app.cli.command("create-admin")
    @click.option("--name", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option()
    def create_admin(name, email, password):
        """Create an administrator account."""
        db.create_all()
        email = email.strip().lower()
        if User.query.filter_by(email=email).first():
            raise click.ClickException("An account already uses that email.")
        user = User(name=name.strip(), email=email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Administrator {email} created.")

    return app


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


__all__ = ["create_app", "db", "User", "Subject", "Quiz", "Question", "Option", "Attempt", "Answer"]
