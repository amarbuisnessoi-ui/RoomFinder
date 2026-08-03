from flask import Blueprint
from flask import session
from flask import redirect
from flask import render_template
from database.db import get_db
user_bp = Blueprint(
    "user",
    __name__
)


@user_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    role = session["role"]

    if role == "user":

        conn = get_db()

        available_rooms = conn.execute("""
        SELECT *
        FROM rooms
        WHERE status='available'
        ORDER BY created_at DESC
        LIMIT 6
        """).fetchall()

        conn.close()

        return render_template(
            "user_dashboard.html",
            fullname=session["fullname"],
            available_rooms=available_rooms
        )

    if role == "owner":
        return redirect("/owner/dashboard")

    if role == "admin":
        return redirect("/admin")

    return "Unknown Role"