import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "local-dev-key-change-before-deploy")
url = os.environ.get("DATABASE_URL", "sqlite:///vazifalar.db")
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql+psycopg://", 1)
elif url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

def signed_in(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
@signed_in
def home():
    tasks = Task.query.filter_by(user_id=session["user_id"]).order_by(Task.id.desc()).all()
    done = sum(t.completed for t in tasks)
    return render_template("index.html", tasks=tasks, count=len(tasks), done=done)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(name) < 3:
            flash("Foydalanuvchi nomi kamida 3 ta belgidan iborat bo‘lsin.")
        elif len(password) < 8:
            flash("Parol kamida 8 ta belgidan iborat bo‘lsin.")
        elif User.query.filter_by(username=name).first():
            flash("Bu foydalanuvchi nomi band.")
        else:
            user = User(username=name, password_hash=generate_password_hash(password))
            db.session.add(user); db.session.commit()
            session["user_id"] = user.id; session["username"] = user.username
            return redirect(url_for("home"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and check_password_hash(user.password_hash, request.form.get("password", "")):
            session["user_id"] = user.id; session["username"] = user.username
            return redirect(url_for("home"))
        flash("Foydalanuvchi nomi yoki parol noto‘g‘ri.")
    return render_template("auth.html", mode="login")

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.post("/add")
@signed_in
def add():
    title = request.form.get("title", "").strip()
    if title:
        db.session.add(Task(title=title, user_id=session["user_id"]))
        db.session.commit()
    return redirect(url_for("home"))

@app.post("/toggle/<int:task_id>")
@signed_in
def toggle(task_id):
    task = Task.query.filter_by(id=task_id, user_id=session["user_id"]).first_or_404()
    task.completed = not task.completed
    db.session.commit()
    return redirect(url_for("home"))

@app.post("/delete/<int:task_id>")
@signed_in
def delete(task_id):
    task = Task.query.filter_by(id=task_id, user_id=session["user_id"]).first_or_404()
    db.session.delete(task); db.session.commit()
    return redirect(url_for("home"))

@app.post("/check")
@signed_in
def check():
    title = request.form.get("title", "").strip().lower()
    found = Task.query.filter_by(user_id=session["user_id"]).all()
    flash("Bu vazifa ro‘yxatda mavjud." if any(t.title.lower() == title for t in found) else "Bu vazifa ro‘yxatda mavjud emas.")
    return redirect(url_for("home"))

@app.post("/clear")
@signed_in
def clear():
    Task.query.filter_by(user_id=session["user_id"]).delete()
    db.session.commit()
    return redirect(url_for("home"))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
