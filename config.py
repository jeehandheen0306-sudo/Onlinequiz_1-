import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-change-before-deployment")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///quizmaster.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
