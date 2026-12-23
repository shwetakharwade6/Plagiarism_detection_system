
import os
import joblib

from datetime import datetime
from getpass import getpass

from dotenv import load_dotenv
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, abort
)
from flask_login import (
    LoginManager, UserMixin, login_user,
    logout_user, login_required, current_user
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import (
    generate_password_hash, check_password_hash
)

# ---------------- CONFIGURATION ----------------

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY", "change-this-secret-key"
)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

if not app.config["SQLALCHEMY_DATABASE_URI"]:
    raise RuntimeError("DATABASE_URL missing in .env file.")

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# ---------------- DATABASE MODELS ----------------

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120), unique=True, nullable=False
    )

    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(
        db.String(20), default="user", nullable=False
    )

    created_at = db.Column(
        db.DateTime, default=datetime.utcnow
    )

    checks = db.relationship(
        "CheckHistory",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )


class CheckHistory(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    submitted_text = db.Column(db.Text, nullable=False)

    prediction = db.Column(db.String(100), nullable=False)

    created_at = db.Column(
        db.DateTime, default=datetime.utcnow
    )


# ---------------- LOAD ML MODEL ----------------

def load_ml_model():

    model_path = os.path.join(BASE_DIR, "best_pipeline.pkl")

    if not os.path.exists(model_path):
        app.logger.warning("best_pipeline.pkl not found.")
        return None

    try:
        pipeline = joblib.load(model_path)
        app.logger.info("ML model loaded successfully.")
        return pipeline

    except Exception:
        app.logger.exception("Unable to load ML model.")
        return None


model = load_ml_model()


# ---------------- USER LOADER ----------------

@login_manager.user_loader
def load_user(user_id):

    return db.session.get(User, int(user_id))


# ---------------- HOME ----------------

@app.route("/")
def index():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    return render_template("landing.html", app_name="PlagiarismGuard")


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill all fields.", "danger")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("register"))

        existing = User.query.filter_by(email=email).first()

        if existing:
            flash("Email already registered.", "danger")
            return redirect(url_for("register"))

        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="user"
        )

        try:
            db.session.add(user)
            db.session.commit()

            flash("Account created successfully. Please login.", "success")
            return redirect(url_for("login"))

        except Exception:
            db.session.rollback()
            app.logger.exception("Registration failed.")
            flash("Registration failed.", "danger")

    return render_template(
        "auth.html",
        mode="register",
        app_name="PlagiarismGuard"
    )


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            login_user(user)

            flash("Login successful.", "success")

            if user.role == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template(
        "auth.html",
        mode="login",
        app_name="PlagiarismGuard"
    )


# ---------------- LOGOUT ----------------

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("Logged out successfully.", "success")

    return redirect(url_for("index"))


# ---------------- USER DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():

    if current_user.role == "admin":
        return redirect(url_for("admin_dashboard"))

    recent = CheckHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(
        CheckHistory.created_at.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        recent=recent,
        model_ready=model is not None,
        app_name="PlagiarismGuard"
    )


# ---------------- PLAGIARISM CHECK ----------------

@app.route("/check", methods=["GET", "POST"])
@login_required
def check_text():

    result = None

    if request.method == "POST":

        text = request.form.get("text_input", "").strip()

        if len(text) < 20:
            flash("Please enter at least 20 characters.", "warning")
            return redirect(url_for("check_text"))

        if len(text) > 30000:
            flash("Text cannot exceed 30,000 characters.", "warning")
            return redirect(url_for("check_text"))

        if model is None:
            flash("ML model is unavailable. Train the model first.", "danger")
            return redirect(url_for("check_text"))

        try:

            predicted = int(model.predict([text])[0])

            is_plagiarized = predicted == 1

            label = (
                "Potentially Plagiarized"
                if is_plagiarized
                else "Likely Original"
            )

            record = CheckHistory(
                user_id=current_user.id,
                submitted_text=text,
                prediction=label
            )

            db.session.add(record)
            db.session.commit()

            result = {
                "text": text,
                "label": label,
                "is_plagiarized": is_plagiarized
            }

        except Exception:

            db.session.rollback()
            app.logger.exception("Prediction failed.")
            flash("Unable to analyze text.", "danger")

    return render_template(
        "check.html",
        result=result,
        model_ready=model is not None,
        app_name="PlagiarismGuard"
    )


# ---------------- HISTORY ----------------

@app.route("/history")
@login_required
def history():

    records = CheckHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(
        CheckHistory.created_at.desc()
    ).all()

    return render_template(
        "history.html",
        records=records,
        app_name="PlagiarismGuard"
    )


# ---------------- DELETE HISTORY ----------------

@app.route("/history/delete/<int:record_id>", methods=["POST"])
@login_required
def delete_history(record_id):

    record = db.session.get(CheckHistory, record_id)

    if record is None:
        abort(404)

    if record.user_id != current_user.id:
        abort(403)

    db.session.delete(record)
    db.session.commit()

    flash("History record deleted.", "success")

    return redirect(url_for("history"))


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin")
@login_required
def admin_dashboard():

    if current_user.role != "admin":
        abort(403)

    users = User.query.filter_by(
        role="user"
    ).order_by(
        User.created_at.desc()
    ).all()

    checks = CheckHistory.query.order_by(
        CheckHistory.created_at.desc()
    ).limit(50).all()

    total_checks = CheckHistory.query.count()

    return render_template(
        "admin.html",
        users=users,
        checks=checks,
        total_checks=total_checks,
        model_ready=model is not None,
        app_name="PlagiarismGuard"
    )


# ---------------- ERROR HANDLERS ----------------

@app.errorhandler(403)
def forbidden(error):

    return render_template(
        "error.html",
        code=403,
        message="You do not have permission to access this page.",
        app_name="PlagiarismGuard"
    ), 403


@app.errorhandler(404)
def not_found(error):

    return render_template(
        "error.html",
        code=404,
        message="The requested page was not found.",
        app_name="PlagiarismGuard"
    ), 404


# ---------------- DATABASE INITIALIZATION ----------------

@app.cli.command("init-db")
def init_db():

    with app.app_context():
        db.create_all()

    print("Database tables created.")


# ---------------- CREATE ADMIN ----------------

@app.cli.command("create-admin")
def create_admin():

    with app.app_context():

        name = input("Admin name: ").strip()
        email = input("Admin email: ").strip().lower()
        password = getpass("Admin password: ")

        if not name or not email or not password:
            print("Invalid details.")
            return

        if len(password) < 8:
            print("Password must be at least 8 characters.")
            return

        existing = User.query.filter_by(email=email).first()

        if existing:
            print("Email already registered.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="admin"
        )

        try:
            db.session.add(admin)
            db.session.commit()
            print("Admin account created successfully.")

        except Exception:
            db.session.rollback()
            app.logger.exception("Admin creation failed.")
            print("Admin creation failed.")


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    import webbrowser
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=True)






#flask --app app create-admin