from flask import Flask
from flask import render_template

from database.models import create_tables
from database.db import get_db
from flask import session , redirect 

# -------------------------
# Blueprints
# -------------------------

from routes.auth import auth_bp
from routes.search import search_bp
from routes.user import user_bp
from routes.owner import owner_bp
from routes.room import room_bp
from routes.booking import booking_bp
from routes.payment import payment_bp
from routes.favorite import favorite_bp
from routes.verification import verification_bp
from routes.owner_booking import owner_booking_bp
from routes.admin import admin_bp

# -------------------------
# App
# -------------------------

app = Flask(__name__)

app.secret_key = "secret123"

# -------------------------
# Register Blueprints
# -------------------------

app.register_blueprint(auth_bp)
app.register_blueprint(search_bp)
app.register_blueprint(user_bp)
app.register_blueprint(owner_bp)
app.register_blueprint(room_bp)
app.register_blueprint(booking_bp)
app.register_blueprint(payment_bp)
app.register_blueprint(favorite_bp)
app.register_blueprint(verification_bp)
app.register_blueprint(owner_booking_bp)
app.register_blueprint(admin_bp)
import os
# -------------------------
# Create Database Tables
# -------------------------

create_tables()
# -------------------------
# Home Page
# -------------------------

from flask import session, redirect

@app.route("/")
def home():

    if "user_id" in session:

        if session["role"] == "user":
            return redirect("/dashboard")

        elif session["role"] == "owner":
            return redirect("/owner/dashboard")

        elif session["role"] == "admin":
            return redirect("/admin")

    conn = get_db()

    featured_rooms = conn.execute("""
    SELECT
        rooms.*,
        room_images.image_path
    FROM rooms
    LEFT JOIN room_images
        ON rooms.id = room_images.room_id
        AND room_images.is_cover = 1
    WHERE rooms.status='available'
    """).fetchall()

    latest_rooms = conn.execute("""
    SELECT *
    FROM rooms
    WHERE status='available'
    ORDER BY created_at DESC
    LIMIT 20
    """).fetchall()

    conn.close()

    return render_template(
        "home.html",
        featured_rooms=featured_rooms,
        latest_rooms=latest_rooms
    )
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )