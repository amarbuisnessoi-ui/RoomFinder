from flask import Blueprint
from flask import render_template
from flask import request
from flask import redirect
from flask import session

from database.db import get_db

import os

verification_bp = Blueprint(
    "verification",
    __name__
)

UPLOAD_FOLDER = "static/uploads"


@verification_bp.route(
    "/owner/verify",
    methods=["GET", "POST"]
)
def owner_verify():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "owner":
        return "Access Denied"

    return redirect("/owner/dashboard")

    conn = get_db()

    existing = conn.execute("""
    SELECT *
    FROM owner_verification
    WHERE owner_id=?
    """,
    (
        session["user_id"],
    )
    ).fetchone()

    # Already approved
    if existing and existing["status"] == "approved":

        conn.close()

        return redirect("/owner/dashboard")

    # Waiting for admin
    if existing and existing["status"] == "pending":

        conn.close()

        return """
        <h2>
        Verification already submitted.
        </h2>

        <p>
        Please wait for admin approval.
        </p>

        <a href="/owner/dashboard">
        Back
        </a>
        """

    # Rejected
    if existing and existing["status"] == "rejected":

        conn.execute("""
        DELETE
        FROM owner_verification
        WHERE owner_id=?
        """,
        (
            session["user_id"],
        ))

        conn.commit()

    if request.method == "POST":

        citizenship = request.form[
            "citizenship"
        ]

        image = request.files[
            "document"
        ]

        filename = (
            str(session["user_id"])
            + "_"
            + image.filename
        )

        filepath = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        image.save(filepath)

        conn.execute("""
        INSERT INTO owner_verification(

            owner_id,

            citizenship_number,

            document_image,

            status

        )
        VALUES(?,?,?,?)
        """,
        (
            session["user_id"],

            citizenship,

            filepath,

            "pending"
        ))

        conn.commit()
        check = conn.execute("""
        SELECT *
        FROM owner_verification
        WHERE owner_id=?
        """,
        (session["user_id"],)
        ).fetchone()

        print(dict(check))

        conn.close()

        return """
        <h2>
        Verification Submitted Successfully!
        </h2>

        <p>
        Please wait for admin approval.
        </p>

        <a href="/owner/dashboard">
        Owner Dashboard
        </a>
        """

    conn.close()

    return render_template(
        "owner_verify.html"
    )