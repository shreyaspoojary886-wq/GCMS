from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models.user import User

auth = Blueprint("auth", __name__)


@auth.route("/")
def index():
    return redirect(url_for("auth.login"))


@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect_by_role(current_user.role)
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.check_password(email, password)
        if user:
            login_user(user)
            return redirect_by_role(user.role)
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        phone = request.form.get("phone", "")
        existing = User.get_by_email(email)
        if existing:
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))
        User.create(name, email, password, "public", phone)
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


def redirect_by_role(role):
    if role == "admin":
        return redirect(url_for("admin.dashboard"))
    elif role == "driver":
        return redirect(url_for("driver.dashboard"))
    else:
        return redirect(url_for("public.dashboard"))
