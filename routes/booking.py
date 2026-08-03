from flask import Blueprint
from flask import session
from flask import redirect
from flask import render_template
from flask import request

from database.db import get_db

booking_bp = Blueprint(
    "booking",
    __name__
)


@booking_bp.route(
    "/book/<int:room_id>",
    methods=["GET", "POST"]
)
def book_room(room_id):

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "user":
        return "Only room seekers can book rooms."

    conn = get_db()

    room = conn.execute("""
    SELECT *
    FROM rooms
    WHERE id=?
    AND status='available'
    """,
    (room_id,)
    ).fetchone()

    if room is None:

        conn.close()

        return "Room not found."

    if request.method == "POST":

        checkin = request.form["checkin"]

        checkout = request.form["checkout"]

        already = conn.execute("""
        SELECT *
        FROM bookings
        WHERE room_id=?
        AND user_id=?
        AND booking_status='pending'
        """,
        (
            room_id,
            session["user_id"]
        )
        ).fetchone()

        if already:

            conn.close()

            return """
            <h2>
            Booking request already submitted.
            </h2>

            <a href="/mybookings">
            My Bookings
            </a>
            """

        conn.execute("""
        INSERT INTO bookings(

            room_id,

            user_id,
            owner_id,

            checkin,

            checkout,

            booking_status

        )

        VALUES(?,?,?,?,?,?)
        """,
        (
            room_id,

            session["user_id"],
            room['owner_id'],

            checkin,

            checkout,

            "pending"
        ))

        conn.commit()

        conn.close()
        conn.commit()
        booking_id = conn.execute(
        "SELECT last_insert_rowid()"
        ).fetchone()[0]
        return redirect(f"/payment/{booking_id}")

    conn.close()

    return render_template(
        "booking.html",
        room=room
    )


@booking_bp.route("/mybookings")
def my_bookings():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "user":
        return "Access Denied"

    conn = get_db()

    bookings = conn.execute("""

    SELECT

        bookings.*,

        rooms.title,

        rooms.location,

        rooms.cover_image

    FROM bookings

    JOIN rooms
    ON bookings.room_id = rooms.id

    WHERE bookings.user_id = ?

    ORDER BY bookings.id DESC

    """,
    (
        session["user_id"],
    )
    ).fetchall()

    print("Logged in user:", session["user_id"])
    print("Role:", session["role"])
    print("Bookings found:", len(bookings))

    for booking in bookings:
        print(dict(booking))

    conn.close()

    return render_template(
        "my_bookings.html",
        bookings=bookings
    )