from flask import Blueprint
from flask import session
from flask import redirect
from flask import render_template

from database.db import get_db

owner_bp = Blueprint(
    "owner",
    __name__
)

@owner_bp.route("/owner/dashboard")
def owner_dashboard():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "owner":
        return "Access Denied"
     

    conn = get_db()
    total_earnings = conn.execute("""
    SELECT COALESCE(SUM(rooms.price),0)
    FROM bookings
    JOIN rooms
    ON bookings.room_id = rooms.id
    WHERE bookings.owner_id = ?
    AND bookings.booking_status = 'confirmed'
    """, (session["user_id"],)).fetchone()[0]
    rooms = conn.execute("""
    SELECT
    rooms.*,
    room_images.image_path
    FROM rooms
    LEFT JOIN room_images
    ON rooms.id = room_images.room_id
    AND room_images.is_cover = 1
    WHERE owner_id=?
    """, (session["user_id"],)).fetchall()
    pending_bookings = conn.execute("""
    SELECT COUNT(*)
    FROM bookings
    WHERE owner_id=?
    AND booking_status='pending'
    """, (session["user_id"],)).fetchone()[0]

    confirmed_bookings = conn.execute("""
    SELECT COUNT(*)
    FROM bookings
    WHERE owner_id=?
    AND booking_status='confirmed'
    """, (session["user_id"],)).fetchone()[0]
    

    conn.close()
    return render_template(
    "owner_dashboard.html",
    fullname=session["fullname"],
    rooms=rooms,
    total_earnings=total_earnings,
    pending_bookings=pending_bookings,
    confirmed_bookings=confirmed_bookings
     )