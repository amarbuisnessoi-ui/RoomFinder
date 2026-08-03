from flask import Blueprint
from flask import session
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
import hmac
import hashlib
import base64
import urllib.parse
from database.db import get_db

import uuid

payment_bp = Blueprint(
    "payment",
    __name__
)
def generate_signature(message):

    secret = "8gBm/:&EnhH.1/q"

    digest = hmac.new(
        secret.encode(),
        message.encode(),
        hashlib.sha256
    ).digest()

    return base64.b64encode(digest).decode()


@payment_bp.route("/payment/success")
def payment_success():

    return """
    <h2>Payment Success</h2>
    <p>Payment verified successfully.</p>
    <a href="/mybookings">My Bookings</a>
    """


@payment_bp.route("/payment/failure")
def payment_failure():

    return """
    <h2>Payment Failed</h2>
    <p>Your payment was cancelled or failed.</p>
    <a href="/mybookings">Back</a>
    """


@payment_bp.route(
    "/payment/<int:booking_id>",
    methods=["GET", "POST"]
)
def payment(booking_id):

    if "user_id" not in session:
        return redirect("/login")

    success_url = url_for(
        "payment.payment_success",
        _external=True
    )

    failure_url = url_for(
        "payment.payment_failure",
        _external=True
    )

    print("Success URL:", success_url)
    print("Failure URL:", failure_url)

    conn = get_db()

    booking = conn.execute("""
    SELECT
        bookings.*,
        rooms.title,
        rooms.price
    FROM bookings
    JOIN rooms
    ON bookings.room_id = rooms.id
    WHERE bookings.id = ?
    """,
    (booking_id,)
    ).fetchone()

    if booking is None:
        conn.close()
        return "Booking not found."

    # Owner must accept booking before payment
    if booking["booking_status"] != "accepted":
        conn.close()
        return """
        <h2>Booking not accepted yet.</h2>
        <p>Please wait until the owner accepts your booking.</p>
        <a href="/mybookings">Back</a>
        """

    payment = conn.execute("""
    SELECT *
    FROM payments
    WHERE booking_id = ?
    """,
    (booking_id,)
    ).fetchone()

    if payment is None:

        transaction_id = str(uuid.uuid4())

        conn.execute("""
        INSERT INTO payments(
            booking_id,
            amount,
            method,
            transaction_id,
            status
        )
        VALUES(?,?,?,?,?)
        """,
        (
            booking_id,
            booking["price"],
            "",
            transaction_id,
            "pending"
        ))

        conn.commit()

        payment = conn.execute("""
        SELECT *
        FROM payments
        WHERE booking_id = ?
        """,
        (booking_id,)
        ).fetchone()

    if request.method == "POST":

        amount = "{:.2f}".format(booking["price"])

        transaction_uuid = str(uuid.uuid4())

        conn.execute("""
        UPDATE payments
        SET transaction_id = ?
        WHERE id = ?
        """, (transaction_uuid, payment["id"]))

        conn.commit()

        product_code = "EPAYTEST"
        message = (
        f"total_amount={amount},"
        f"transaction_uuid={transaction_uuid},"
        f"product_code={product_code}"
         )
         

        signature = generate_signature(message)
        print(message)
        print(signature)
        esewa = {

         "amount": amount,

         "tax_amount": "0",

         "total_amount": amount,

         "transaction_uuid": transaction_uuid,

         "product_code": product_code,

         "product_service_charge": "0",

         "product_delivery_charge": "0",

         "success_url": success_url,

         "failure_url": failure_url,

         "signed_field_names":"total_amount,transaction_uuid,product_code",

         "signature": signature

         }
        conn.close()
        print(esewa)
        return render_template(
        "esewa_redirect.html",
        esewa=esewa
         )
   
    conn.close() 
    return render_template(
        "payment.html",
        booking=booking,
        payment=payment
    )
    