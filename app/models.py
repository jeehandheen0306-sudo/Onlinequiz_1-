from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db


teacher_subject_assignments = db.Table(
    "teacher_subject_assignments",
    db.Column("teacher_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("subject_id", db.Integer, db.ForeignKey("subject.id"), primary_key=True),
)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    department = db.Column(db.String(100))
    roll_number = db.Column(db.String(20))
    school_class = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    assigned_subjects = db.relationship(
        "Subject",
        secondary=teacher_subject_assignments,
        back_populates="teachers",
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, default="")
    teachers = db.relationship(
        "User",
        secondary=teacher_subject_assignments,
        back_populates="assigned_subjects",
    )
    quizzes = db.relationship("Quiz", back_populates="subject", cascade="all, delete-orphan")


class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    difficulty = db.Column(db.String(20), default="Medium")
    time_limit = db.Column(db.Integer, default=15)
    status = db.Column(db.String(20), default="Active")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    subject = db.relationship("Subject", back_populates="quizzes")
    teacher = db.relationship("User", foreign_keys=[teacher_id])
    questions = db.relationship("Question", back_populates="quiz", cascade="all, delete-orphan", order_by="Question.id")
    attempts = db.relationship("Attempt", back_populates="quiz", cascade="all, delete-orphan")

    @property
    def total_marks(self):
        return sum(question.marks for question in self.questions)


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    text = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Integer, default=1)
    question_type = db.Column(db.String(20), default="MCQ")
    quiz = db.relationship("Quiz", back_populates="questions")
    options = db.relationship("Option", back_populates="question", cascade="all, delete-orphan", order_by="Option.id")


class Option(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"), nullable=False)
    text = db.Column(db.String(255), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    question = db.relationship("Question", back_populates="options")


class Attempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable=False)
    started_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = db.Column(db.DateTime)
    score = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="In progress")
    student = db.relationship("User", foreign_keys=[student_id])
    quiz = db.relationship("Quiz", back_populates="attempts")
    answers = db.relationship("Answer", back_populates="attempt", cascade="all, delete-orphan")


class Answer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("attempt.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey("option.id"))
    is_correct = db.Column(db.Boolean, default=False)
    marks_obtained = db.Column(db.Integer, default=0)
    attempt = db.relationship("Attempt", back_populates="answers")
    question = db.relationship("Question")
    selected_option = db.relationship("Option")
