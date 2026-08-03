from flask import Blueprint
from flask import session
from flask import request
from flask import redirect
from flask import render_template

from database.db import get_db

import os
import uuid

room_bp = Blueprint(
    "room",
    __name__
)

UPLOAD_FOLDER = "static/uploads"


@room_bp.route(
    "/room/add",
    methods=["GET", "POST"]
)
def add_room():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "owner":
        return "Only owners can upload rooms."

    conn = get_db()

    verification = conn.execute("""
    SELECT *
    FROM owner_verification
    WHERE owner_id=?
    AND status='approved'
    """,
    (
        session["user_id"],
    )
    ).fetchone()

    if verification is None:

        conn.close()

        return """
        <h2>Your owner account is not verified.</h2>

        <a href="/owner/verify">
        Verify Now
        </a>
        """

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        location = request.form["location"]
        price = request.form["price"]

        image = request.files["room_image"]

        filename = ""

        if image and image.filename != "":

            extension = image.filename.rsplit(".", 1)[1]

            filename = str(uuid.uuid4()) + "." + extension

            filepath = os.path.join(
                UPLOAD_FOLDER,
                filename
            )

            image.save(filepath)

            image_path = "uploads/" + filename

        else:

            image_path = ""

        conn.execute("""
        INSERT INTO rooms(

            owner_id,

            title,

            description,

            location,

            price,

            cover_image,

            status

        )

        VALUES(?,?,?,?,?,?,?)
        """,
        (
            session["user_id"],
            title,
            description,
            location,
            price,
            image_path,
            "pending"
        ))

        conn.commit()

        conn.close()

        return redirect("/myrooms")

    conn.close()

    return render_template(
        "add_room.html"
    )


@room_bp.route("/myrooms")
def my_rooms():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    rooms = conn.execute("""
    SELECT *
    FROM rooms
    WHERE owner_id=?
    ORDER BY id DESC
    """,
    (
        session["user_id"],
    )
    ).fetchall()

    conn.close()

    return render_template(
        "my_rooms.html",
        rooms=rooms
    )


@room_bp.route("/room/<int:id>")
def room_details(id):

    conn = get_db()

    room = conn.execute("""
    SELECT *

    FROM rooms

    WHERE id=?

    AND status='available'
    """,
    (
        id,
    )
    ).fetchone()

    conn.close()

    if room is None:

        return "Room not found."

    return render_template(
        "room.html",
        room=room
    )