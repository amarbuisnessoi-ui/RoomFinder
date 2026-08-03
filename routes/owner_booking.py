from flask import Blueprint
from flask import session
from flask import redirect
from flask import render_template

from database.db import get_db

owner_booking_bp = Blueprint(
    "owner_booking",
    __name__
)


@owner_booking_bp.route("/owner/bookings")
def owner_bookings():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "owner":
        return "Access Denied"

    conn = get_db()
    print("Logged in owner:", session["user_id"])

    rows = conn.execute("""
    SELECT * FROM bookings
     """).fetchall()

    print("Bookings table:")
    for row in rows:
         print(dict(row))

    bookings = conn.execute("""
    SELECT
    bookings.*,
    rooms.title,
    rooms.location,
    rooms.cover_image,
    users.fullname,
    users.email
    FROM bookings
    JOIN rooms ON bookings.room_id = rooms.     id
    JOIN users ON bookings.user_id = users.id
    WHERE rooms.owner_id = ?
    ORDER BY bookings.id DESC
    """, (session["user_id"],)).fetchall()

    print("Bookings found:", len(bookings))

    for booking in bookings:
        print(dict(booking))
    conn.close()
    return render_template(
          "owner_bookings.html",
           bookings=bookings
         )

@owner_booking_bp.route("/owner/booking/accept/<int:id>")
def accept_booking(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    conn.execute("""
    UPDATE bookings
    SET booking_status='accepted'
    WHERE id=?
    """, (id,))

    conn.commit()

    return redirect("/owner/bookings")


@owner_booking_bp.route("/owner/booking/reject/<int:id>")
def reject_booking(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    conn.execute("""
    UPDATE bookings
    SET booking_status='rejected'
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/owner/bookings")
