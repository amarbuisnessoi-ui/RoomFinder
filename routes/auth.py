from flask import Blueprint
from flask import render_template
from flask import request
from flask import redirect
from flask import session

from database.db import get_db
from security.password_hash import hash_password

auth_bp = Blueprint(
    "auth",
    __name__
)

# Permanent Admin Email
ADMIN_EMAIL = "amarmahat48@gmail.com"


@auth_bp.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        fullname = request.form["fullname"].strip()

        email = request.form["email"].strip().lower()

        password = hash_password(
            request.form["password"]
        )

        role = request.form["role"]

        # Force your account to always be admin
        if email == ADMIN_EMAIL:
            role = "admin"

        conn = get_db()

        existing = conn.execute("""
        SELECT *
        FROM users
        WHERE email=?
        """,
        (email,)
        ).fetchone()

        if existing:

            conn.close()

            return """
            <h2>Email already registered.</h2>

            <a href="/register">
            Back
            </a>
            """

        conn.execute("""
        INSERT INTO users(

            fullname,
            email,
            password,
            role

        )
        VALUES(?,?,?,?)
        """,
        (
            fullname,
            email,
            password,
            role
        ))

        conn.commit()

        conn.close()

        return redirect("/login")

    return render_template(
        "register.html"
    )


@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()

        password = hash_password(
            request.form["password"]
        )

        conn = get_db()

        user = conn.execute("""
        SELECT *
        FROM users
        WHERE email=?
        """,
        (email,)
        ).fetchone()

        conn.close()

        if not user:

            return """
            <h2>User not found.</h2>

            <a href="/login">
            Try Again
            </a>
            """

        if password != user["password"]:

            return """
            <h2>Wrong Password.</h2>

            <a href="/login">
            Try Again
            </a>
            """

        session["user_id"] = user["id"]

        session["fullname"] = user["fullname"]

        session["email"] = user["email"]

        # Always make your email admin
        if user["email"] == ADMIN_EMAIL:

            session["role"] = "admin"

        else:

            session["role"] = user["role"]

        return redirect("/dashboard")

    return render_template(
        "login.html"
    )


@auth_bp.route("/logout")
def logout():

    session.clear()

    return redirect("/")