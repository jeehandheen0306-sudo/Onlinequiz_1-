from datetime import datetime, timezone
from functools import wraps
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from .extensions import db
from .models import Answer, Attempt, Option, Question, Quiz, Subject, User


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def register_routes(app):
    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return render_template("landing.html", subjects=Subject.query.order_by(Subject.name).all())

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name, email = request.form.get("name", "").strip(), request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            role = request.form.get("role", "student")
            if not name or not email or len(password) < 8 or role not in ("student", "teacher"):
                flash("Enter your name and email, choose a role, and use a password of at least 8 characters.", "error")
            elif password != confirm_password:
                flash("The passwords do not match.", "error")
            elif User.query.filter_by(email=email).first():
                flash("An account already uses that email.", "error")
            else:
                user = User(name=name, email=email, role=role, department=request.form.get("department", "").strip() or None)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash("Your account was created. Please sign in.", "success")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(request.form.get("password", "")):
                login_user(user, remember=request.form.get("remember") == "on")
                return redirect(url_for("dashboard"))
            flash("Email or password is incorrect.", "error")
        return render_template("login.html")

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("index"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        subjects = Subject.query.order_by(Subject.name).all()
        if current_user.role == "student":
            attempts = Attempt.query.filter_by(student_id=current_user.id).order_by(Attempt.started_at.desc()).all()
            return render_template("student.html", subjects=subjects, quizzes=Quiz.query.filter_by(status="Active").all(), attempts=attempts)
        if current_user.role == "teacher":
            assigned_subject_ids = [subject.id for subject in current_user.assigned_subjects]
            quizzes = (
                Quiz.query.filter_by(teacher_id=current_user.id)
                .filter(Quiz.subject_id.in_(assigned_subject_ids))
                .order_by(Quiz.created_at.desc())
                .all()
            )
            return render_template("teacher.html", quizzes=quizzes, students=User.query.filter_by(role="student").count())
        teachers = User.query.filter_by(role="teacher").order_by(User.name).all()
        return render_template(
            "admin.html",
            users=User.query.order_by(User.created_at.desc()).all(),
            subjects=subjects,
            teachers=teachers,
            quizzes=Quiz.query.all(),
            attempts=Attempt.query.filter_by(status="Completed").all(),
        )

    @app.route("/teacher/quizzes/new", methods=["GET", "POST"])
    @role_required("teacher")
    def create_quiz():
        subjects = sorted(current_user.assigned_subjects, key=lambda subject: subject.name.lower())
        if request.method == "POST":
            subject = db.session.get(Subject, request.form.get("subject_id", type=int))
            title = request.form.get("title", "").strip()
            raw_questions = request.form.getlist("question_text[]")
            if not subject or subject not in current_user.assigned_subjects:
                flash("You can only create quizzes for subjects assigned to you.", "error")
            elif not title or not raw_questions or not any(q.strip() for q in raw_questions):
                flash("Choose a subject, add a title and include at least one question.", "error")
            else:
                quiz = Quiz(title=title, subject=subject, teacher=current_user,
                            difficulty=request.form.get("difficulty", "Medium") if request.form.get("difficulty") in ("Easy", "Medium", "Hard") else "Medium",
                            time_limit=max(1, min(request.form.get("time_limit", type=int) or 15, 180)))
                db.session.add(quiz)
                for index, text in enumerate(raw_questions):
                    text = text.strip()
                    if not text:
                        continue
                    choices = [request.form.get(f"option_{index}_{j}", "").strip() for j in range(4)]
                    correct = request.form.get(f"correct_{index}", type=int)
                    if not all(choices) or correct not in range(4):
                        db.session.rollback()
                        flash("Each question needs four options and one correct answer. Check all question cards.", "error")
                        return render_template("create_quiz.html", subjects=subjects)
                    question = Question(text=text, marks=max(1, request.form.get(f"marks_{index}", type=int) or 1))
                    question.options.extend(Option(text=value, is_correct=(j == correct)) for j, value in enumerate(choices))
                    quiz.questions.append(question)
                db.session.commit()
                flash("Quiz created and published.", "success")
                return redirect(url_for("dashboard"))
        return render_template("create_quiz.html", subjects=subjects)

    @app.route("/quiz/<int:quiz_id>")
    @role_required("student")
    def take_quiz(quiz_id):
        quiz = db.get_or_404(Quiz, quiz_id)
        if quiz.status != "Active" or not quiz.questions:
            abort(404)
        return render_template("quiz.html", quiz=quiz)

    @app.route("/quiz/<int:quiz_id>/submit", methods=["POST"])
    @role_required("student")
    def submit_quiz(quiz_id):
        quiz = db.get_or_404(Quiz, quiz_id)
        if quiz.status != "Active" or not quiz.questions:
            abort(404)
        attempt = Attempt(
            student=current_user,
            quiz=quiz,
            status="Completed",
            completed_at=datetime.now(timezone.utc),
            score=0,
        )
        for question in quiz.questions:
            selected_id = request.form.get(f"question_{question.id}", type=int)
            selected = next((option for option in question.options if option.id == selected_id), None)
            correct = bool(selected and selected.is_correct)
            marks = question.marks if correct else 0
            attempt.score += marks
            attempt.answers.append(Answer(question=question, selected_option=selected, is_correct=correct, marks_obtained=marks))
        total = quiz.total_marks
        attempt.status = "Pass" if total and attempt.score / total >= 0.5 else "Fail"
        db.session.add(attempt)
        db.session.commit()
        return redirect(url_for("result", attempt_id=attempt.id))

    @app.route("/results/<int:attempt_id>")
    @login_required
    def result(attempt_id):
        attempt = db.get_or_404(Attempt, attempt_id)
        if current_user.role != "admin" and attempt.student_id != current_user.id:
            abort(403)
        return render_template("result.html", attempt=attempt)

    @app.route("/admin/subjects", methods=["POST"])
    @role_required("admin")
    def add_subject():
        name = request.form.get("name", "").strip()
        if not name:
            flash("Enter a subject name.", "error")
        elif Subject.query.filter_by(name=name).first():
            flash("That subject already exists.", "error")
        else:
            db.session.add(Subject(name=name, description=request.form.get("description", "").strip()))
            db.session.commit()
            flash("Subject added.", "success")
        return redirect(url_for("dashboard"))

    @app.route("/admin/users/<int:user_id>/role", methods=["POST"])
    @role_required("admin")
    def change_role(user_id):
        user = db.get_or_404(User, user_id)
        role = request.form.get("role")
        if role in ("student", "teacher", "admin"):
            user.role = role
            if role != "teacher":
                user.assigned_subjects.clear()
            db.session.commit()
            flash(f"Updated {user.name}'s role.", "success")
        return redirect(url_for("dashboard"))

    @app.route("/admin/teacher-subjects", methods=["POST"])
    @role_required("admin")
    def assign_teacher_subject():
        teacher = db.get_or_404(User, request.form.get("teacher_id", type=int))
        subject = db.get_or_404(Subject, request.form.get("subject_id", type=int))
        if teacher.role != "teacher":
            flash("Choose an account with the teacher role.", "error")
        elif subject in teacher.assigned_subjects:
            flash("That teacher is already assigned to this subject.", "error")
        else:
            teacher.assigned_subjects.append(subject)
            db.session.commit()
            flash(f"Assigned {teacher.name} to {subject.name}.", "success")
        return redirect(url_for("dashboard"))

    @app.route("/admin/teacher-subjects/remove", methods=["POST"])
    @role_required("admin")
    def remove_teacher_subject():
        teacher = db.get_or_404(User, request.form.get("teacher_id", type=int))
        subject = db.get_or_404(Subject, request.form.get("subject_id", type=int))
        if subject in teacher.assigned_subjects:
            teacher.assigned_subjects.remove(subject)
            db.session.commit()
            flash(f"Removed {teacher.name} from {subject.name}.", "success")
        return redirect(url_for("dashboard"))

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, message="You do not have access to that page."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="We couldn't find that page."), 404
