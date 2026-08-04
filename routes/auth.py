from flask import Blueprint
from flask import render_template
from flask import request
from flask import redirect
from flask import session

from database.db import get_db
from security.password_hash import hash_password
from security.password_hash import check_password
from security.email_sender import send_otp_email

import secrets
import hashlib
from datetime import datetime
from datetime import timedelta


auth_bp = Blueprint(
    "auth",
    __name__
)


# Permanent Admin Email
ADMIN_EMAIL = "amarmahat48@gmail.com"


def hash_otp(otp):

    return hashlib.sha256(
        otp.encode()
    ).hexdigest()


def generate_otp():

    return str(
        secrets.randbelow(1000000)
    ).zfill(6)


@auth_bp.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        fullname = request.form["fullname"].strip()

        email = request.form["email"].strip().lower()

        raw_password = request.form["password"]

        # Never trust role sent by browser
        if email == ADMIN_EMAIL:

            role = "admin"

        else:

            role = "user"

            if request.form.get("role") == "owner":

                role = "owner"

        password = hash_password(
            raw_password
        )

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

        # New accounts are unverified
        cursor = conn.execute("""
        INSERT INTO users(

            fullname,
            email,
            password,
            role,
            email_verified

        )
        VALUES(?,?,?,?,?)
        """,
        (
            fullname,
            email,
            password,
            role,
            0
        ))

        user_id = cursor.lastrowid

        otp = generate_otp()

        otp_hash = hash_otp(otp)

        expires_at = (
            datetime.utcnow()
            + timedelta(minutes=10)
        ).isoformat()

        conn.execute("""
        INSERT INTO email_verification(

            user_id,
            otp_hash,
            expires_at,
            attempts

        )
        VALUES(?,?,?,?)
        """,
        (
            user_id,
            otp_hash,
            expires_at,
            0
        ))

        conn.commit()

        conn.close()

        try:

            send_otp_email(
                email,
                otp
            )

        except Exception as error:

            print(
                "EMAIL ERROR:",
                error
            )

            return """
            <h2>Account created, but email could not be sent.</h2>

            <p>
            Please contact the administrator.
            </p>
            """

        session["verification_user_id"] = user_id

        return redirect(
            "/verify-email"
        )

    return render_template(
        "register.html"
    )


@auth_bp.route(
    "/verify-email",
    methods=["GET", "POST"]
)
def verify_email():

    user_id = session.get(
        "verification_user_id"
    )

    if not user_id:

        return redirect("/register")

    conn = get_db()

    user = conn.execute("""
    SELECT *
    FROM users
    WHERE id=?
    """,
    (user_id,)
    ).fetchone()

    if not user:

        conn.close()

        return "User not found."

    if user["email_verified"] == 1:

        conn.close()

        return redirect("/login")

    verification = conn.execute("""
    SELECT *
    FROM email_verification
    WHERE user_id=?
    ORDER BY id DESC
    LIMIT 1
    """,
    (user_id,)
    ).fetchone()

    if not verification:

        conn.close()

        return "Verification code not found."

    if request.method == "POST":

        otp = request.form[
            "otp"
        ].strip()

        # Maximum 5 attempts
        if verification["attempts"] >= 5:

            conn.close()

            return """
            <h2>Too many attempts.</h2>

            <p>
            Please request a new verification code.
            </p>
            """

        expires_at = datetime.fromisoformat(
            verification["expires_at"]
        )

        if datetime.utcnow() > expires_at:

            conn.close()

            return """
            <h2>OTP expired.</h2>

            <p>
            Please request a new verification code.
            </p>
            """

        if hash_otp(otp) != verification["otp_hash"]:

            conn.execute("""
            UPDATE email_verification
            SET attempts = attempts + 1
            WHERE id=?
            """,
            (
                verification["id"],
            ))

            conn.commit()

            conn.close()

            return """
            <h2>Invalid verification code.</h2>

            <a href="/verify-email">
            Try Again
            </a>
            """

        conn.execute("""
        UPDATE users
        SET email_verified=1
        WHERE id=?
        """,
        (
            user_id,
        ))

        conn.execute("""
        DELETE FROM email_verification
        WHERE user_id=?
        """,
        (
            user_id,
        ))

        conn.commit()

        conn.close()

        session.pop(
            "verification_user_id",
            None
        )

        return """
        <h2>Email verified successfully! ✅</h2>

        <p>
        Your RoomFinder account is now verified.
        </p>

        <a href="/login">
        Login
        </a>
        """

    conn.close()

    return render_template(
        "verify_email.html",
        email=user["email"]
    )


@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form[
            "email"
        ].strip().lower()

        password = request.form["password"]
        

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

        if not check_password(password,user["password"]):

            return """
            <h2>Wrong Password.</h2>

            <a href="/login">
            Try Again
            </a>
            """

        # Email verification check
        if user["email_verified"] != 1:

            session[
                "verification_user_id"
            ] = user["id"]

            return redirect(
                "/verify-email"
            )

        session["user_id"] = user["id"]

        session["fullname"] = user["fullname"]

        session["email"] = user["email"]

        if user["email"] == ADMIN_EMAIL:

            session["role"] = "admin"

        else:

            session["role"] = user["role"]

        if user["role"] == "owner":

            return redirect(
                "/owner/dashboard"
            )

        if user["role"] == "admin":

            return redirect(
                "/admin"
            )

        return redirect(
            "/dashboard"
        )

    return render_template(
        "login.html"
    )


@auth_bp.route("/logout")
def logout():

    session.clear()

    return redirect("/")