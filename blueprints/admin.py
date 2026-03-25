from flask import Blueprint, flash, redirect, render_template, request

from db import get_db
from utils.auth import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_users FROM users WHERE role='user'")
    total_users = cursor.fetchone()["total_users"]

    cursor.execute("SELECT COUNT(*) AS total_vehicles FROM vehicles")
    total_vehicles = cursor.fetchone()["total_vehicles"]

    cursor.execute("SELECT COUNT(*) AS total_bookings FROM bookings")
    total_bookings = cursor.fetchone()["total_bookings"]

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_vehicles=total_vehicles,
        total_bookings=total_bookings,
    )


@admin_bp.route("/admin/users")
@admin_required
def admin_users():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email, role FROM users ORDER BY id DESC")
    users = cursor.fetchall()
    return render_template("admin_users.html", users=users)


@admin_bp.route("/admin/vehicles", methods=["GET", "POST"])
@admin_required
def admin_vehicles():
    db = get_db()

    if request.method == "POST":
        name = request.form.get("name")
        vehicle_type = request.form.get("type")
        price_per_day = request.form.get("price_per_day")
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO vehicles(name, type, price_per_day) VALUES(%s,%s,%s)",
            (name, vehicle_type, price_per_day),
        )
        db.commit()
        flash("Vehicle added successfully.", "success")
        return redirect("/admin/vehicles")

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vehicles ORDER BY id DESC")
    vehicles_data = cursor.fetchall()
    return render_template("admin_vehicles.html", vehicles=vehicles_data)


@admin_bp.route("/admin/vehicles/edit/<int:vehicle_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_vehicle(vehicle_id):
    db = get_db()

    if request.method == "POST":
        name = request.form.get("name")
        vehicle_type = request.form.get("type")
        price_per_day = request.form.get("price_per_day")
        cursor = db.cursor()
        cursor.execute(
            "UPDATE vehicles SET name=%s, type=%s, price_per_day=%s WHERE id=%s",
            (name, vehicle_type, price_per_day, vehicle_id),
        )
        db.commit()
        flash("Vehicle updated successfully.", "success")
        return redirect("/admin/vehicles")

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vehicles WHERE id=%s", (vehicle_id,))
    vehicle = cursor.fetchone()
    if not vehicle:
        flash("Vehicle not found.", "danger")
        return redirect("/admin/vehicles")
    return render_template("admin_edit_vehicle.html", vehicle=vehicle)


@admin_bp.route("/admin/vehicles/delete/<int:vehicle_id>", methods=["POST"])
@admin_required
def admin_delete_vehicle(vehicle_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM vehicles WHERE id=%s", (vehicle_id,))
    db.commit()
    flash("Vehicle removed successfully.", "success")
    return redirect("/admin/vehicles")


@admin_bp.route("/admin/bookings", methods=["GET", "POST"])
@admin_required
def admin_bookings():
    db = get_db()

    if request.method == "POST":
        booking_id = request.form.get("booking_id")
        status = request.form.get("status")
        cursor = db.cursor()
        cursor.execute("UPDATE bookings SET status=%s WHERE id=%s", (status, booking_id))
        db.commit()
        flash("Booking status updated.", "success")
        return redirect("/admin/bookings")

    status_filter = request.args.get("status")
    valid_statuses = {"pending", "confirmed", "completed", "cancelled"}
    status_clause = ""
    params = []
    if status_filter in valid_statuses:
        status_clause = " AND bookings.status=%s "
        params.append(status_filter)

    cursor = db.cursor(dictionary=True)
    cursor.execute(
        f"""
        SELECT
            bookings.id,
            users.username,
            vehicles.name AS vehicle_name,
            bookings.booking_type,
            bookings.status,
            bookings.start_datetime,
            bookings.end_datetime,
            bookings.total_amount,
            bookings.booking_date
        FROM bookings
        JOIN users ON users.id = bookings.user_id
        JOIN vehicles ON vehicles.id = bookings.vehicle_id
        WHERE 1=1
        {status_clause}
        ORDER BY bookings.start_datetime DESC
        """,
        tuple(params),
    )
    records = cursor.fetchall()
    return render_template("admin_bookings.html", records=records, selected_status=status_filter)

