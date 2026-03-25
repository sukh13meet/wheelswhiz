from flask import Blueprint, flash, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        hashed_password = generate_password_hash(password)

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user:
            flash("Email already exists!", "danger")
            return redirect("/register")

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO users(username,email,password,role) VALUES(%s,%s,%s,%s)",
            (username, email, hashed_password, "user"),
        )
        db.commit()

        flash("Registration successful! Please login.", "success")
        return redirect("/login")

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user and (
            check_password_hash(user["password"], password)
            or user["password"] == password
        ):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user.get("role", "user")

            # Upgrade plain-text passwords on successful login.
            if user["password"] == password:
                cursor_update = db.cursor()
                cursor_update.execute(
                    "UPDATE users SET password=%s WHERE id=%s",
                    (generate_password_hash(password), user["id"]),
                )
                db.commit()

            return redirect("/vehicles")

        flash("Invalid email or password!", "danger")
        return redirect("/login")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/")

