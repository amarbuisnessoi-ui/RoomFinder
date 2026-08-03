from flask import Blueprint
from flask import session
from flask import redirect

from database.db import get_db

favorite_bp = Blueprint(
    "favorite",
    __name__
)


@favorite_bp.route("/favorite/<int:room_id>")
def favorite(room_id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()

    existing = conn.execute("""

    SELECT *

    FROM favorites

    WHERE user_id=?

    AND room_id=?

    """,
    (
        session["user_id"],
        room_id
    )
    ).fetchone()

    if existing:

        conn.execute("""

        DELETE FROM favorites

        WHERE id=?

        """,
        (
            existing["id"],
        ))

    else:

        conn.execute("""

        INSERT INTO favorites(

            user_id,

            room_id

        )

        VALUES(?,?)

        """,
        (
            session["user_id"],
            room_id
        ))

    conn.commit()

    conn.close()

    return redirect(
        "/room/" + str(room_id)
    )