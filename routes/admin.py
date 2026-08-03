from flask import Blueprint
from flask import session
from flask import redirect
from flask import render_template

from database.db import get_db

admin_bp = Blueprint(
    "admin",
    __name__
)


def is_admin():

    return (
        "user_id" in session
        and session["role"] == "admin"
    )


@admin_bp.route("/admin")
def admin_dashboard():

    if not is_admin():
        return redirect("/login")

    conn = get_db()

    total_users = conn.execute("""
    SELECT COUNT(*)
    FROM users
    """).fetchone()[0]

    total_rooms = conn.execute("""
    SELECT COUNT(*)
    FROM rooms
    """).fetchone()[0]

    available_rooms = conn.execute("""
    SELECT COUNT(*)
    FROM rooms
    WHERE status='available'
    """).fetchone()[0]

    pending_rooms = conn.execute("""

    SELECT
        rooms.*,
        users.fullname,
        users.email

    FROM rooms

    JOIN users

    ON rooms.owner_id=users.id

    WHERE rooms.status='pending'

    ORDER BY rooms.id DESC

    """).fetchall()

    pending_owners = conn.execute("""

    SELECT
        owner_verification.*,
        users.fullname,
        users.email

    FROM owner_verification

    JOIN users

    ON owner_verification.owner_id=users.id

    WHERE owner_verification.status='pending'

    ORDER BY owner_verification.id DESC

    """).fetchall()
    print("Pending owners found:",                              len(pending_owners))

    for owner in pending_owners:
        print(dict(owner))

    conn.close()

    return render_template(

        "admin_dashboard.html",

        total_users=total_users,

        total_rooms=total_rooms,

        available_rooms=available_rooms,

        pending_rooms=pending_rooms,

        pending_owners=pending_owners
    )


@admin_bp.route("/admin/approve_owner/<int:id>")
def approve_owner(id):

    if not is_admin():
        return redirect("/login")

    conn = get_db()

    conn.execute("""

    UPDATE owner_verification

    SET status='approved'

    WHERE id=?

    """,
    (
        id,
    ))

    conn.commit()

    conn.close()

    return redirect("/admin")
   
@admin_bp.route("/admin/approve_room/<int:id>")
def approve_room(id):

    if not is_admin():
        return redirect("/login")

    conn = get_db()

    conn.execute("""
    UPDATE rooms
    SET status='available'
    WHERE id=?
    """, (id,))

    conn.commit()

    conn.close()

    return redirect("/admin")
@admin_bp.route("/admin/reject_room/<int:id>")
def reject_room(id):

    if not is_admin():
        return redirect("/login")

    conn = get_db()

    conn.execute("""
    UPDATE rooms
    SET status='rejected'
    WHERE id=?
    """,
    (id,)
    )

    conn.commit()

    conn.close()

    return redirect("/admin")