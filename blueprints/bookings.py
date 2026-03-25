from flask import Blueprint, flash, redirect, render_template, request, session

from db import get_db
from services.booking_service import create_date_range_booking, parse_datetime_local
from utils.auth import login_required

bookings_bp = Blueprint("bookings", __name__)


@bookings_bp.route("/book/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def book(vehicle_id: int):
    if request.method == "GET":
        return render_template("booking_form.html", service_type="booking", vehicle_id=vehicle_id)

    start_value = request.form.get("start_datetime")
    end_value = request.form.get("end_datetime")
    if not start_value or not end_value:
        flash("Please select start and end date/time.", "warning")
        return redirect(f"/book/{vehicle_id}")

    try:
        start_dt = parse_datetime_local(start_value)
        end_dt = parse_datetime_local(end_value)
    except ValueError:
        flash("Invalid date/time format. Please try again.", "danger")
        return redirect(f"/book/{vehicle_id}")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    try:
        create_date_range_booking(
            cursor=cursor,
            user_id=session["user_id"],
            vehicle_id=vehicle_id,
            booking_type="booking",
            start_dt=start_dt,
            end_dt=end_dt,
        )
        db.commit()
        flash("Booking request submitted successfully.", "success")
        return redirect("/bookings")
    except ValueError as e:
        flash(str(e), "warning")
        return redirect(f"/book/{vehicle_id}")


@bookings_bp.route("/rent/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def rent(vehicle_id: int):
    if request.method == "GET":
        return render_template("booking_form.html", service_type="rental", vehicle_id=vehicle_id)

    start_value = request.form.get("start_datetime")
    end_value = request.form.get("end_datetime")
    if not start_value or not end_value:
        flash("Please select start and end date/time.", "warning")
        return redirect(f"/rent/{vehicle_id}")

    try:
        start_dt = parse_datetime_local(start_value)
        end_dt = parse_datetime_local(end_value)
    except ValueError:
        flash("Invalid date/time format. Please try again.", "danger")
        return redirect(f"/rent/{vehicle_id}")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    try:
        create_date_range_booking(
            cursor=cursor,
            user_id=session["user_id"],
            vehicle_id=vehicle_id,
            booking_type="rental",
            start_dt=start_dt,
            end_dt=end_dt,
        )
        db.commit()
        flash("Rental request submitted successfully.", "success")
        return redirect("/bookings")
    except ValueError as e:
        flash(str(e), "warning")
        return redirect(f"/rent/{vehicle_id}")


@bookings_bp.route("/bookings")
@login_required
def bookings():
    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            vehicles.name,
            vehicles.type,
            bookings.booking_type,
            bookings.status,
            bookings.start_datetime,
            bookings.end_datetime,
            bookings.total_amount,
            bookings.booking_date
        FROM bookings
        JOIN vehicles ON vehicles.id = bookings.vehicle_id
        WHERE bookings.user_id=%s
        ORDER BY bookings.start_datetime DESC
    """
    cursor.execute(query, (user_id,))
    data = cursor.fetchall()
    return render_template("bookings.html", bookings=data)

