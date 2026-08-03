from flask import Blueprint
from flask import render_template
from flask import request

from database.db import get_db

search_bp = Blueprint(
    "search",
    __name__
)


@search_bp.route("/search")
def search_rooms():

    keyword = request.args.get(
        "location",
        ""
    ).strip()

    min_price = request.args.get(
        "min_price",
        ""
    )

    max_price = request.args.get(
        "max_price",
        ""
    )

    conn = get_db()

    query = """

    SELECT *

    FROM rooms

    WHERE status='available'

    """

    values = []

    if keyword:

        query += """

        AND location LIKE ?

        """

        values.append(
            "%" + keyword + "%"
        )

    if min_price:

        query += """

        AND price>=?

        """

        values.append(min_price)

    if max_price:

        query += """

        AND price<=?

        """

        values.append(max_price)

    query += """

    ORDER BY created_at DESC

    """

    rooms = conn.execute(
        query,
        values
    ).fetchall()
    print("Keyword:", keyword)
    print("Rooms found:", len(rooms))
    for room in rooms:
        print(dict(room))
    print("Rooms found:", len(rooms))
    all_rooms = conn.execute("""
    SELECT id, title, location, status
    FROM rooms
     """).fetchall()

    print("----- ALL ROOMS -----")
    for room in all_rooms:
        print(dict(room))

    for room in rooms:
         print(dict(room))

    conn.close()

    return render_template(

        "search.html",

        rooms=rooms,

        keyword=keyword,

        min_price=min_price,

        max_price=max_price
    )