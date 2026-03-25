from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_db
from services.booking_service import create_date_range_booking, parse_datetime_local

app = Flask(__name__)
app.secret_key = "wheelswhiz"


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect("/login")
        return view_func(*args, **kwargs)

    return wrapped_view


def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect("/login")
        if session.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect("/vehicles")
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
def home():
    return render_template("index.html")





@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        hashed_password = generate_password_hash(password)

        db = get_db()
        cursor = db.cursor(dictionary=True)

        # Check existing email
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user:
            flash("Email already exists!", "danger")
            return redirect("/register")

        # Insert new user
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO users(username,email,password,role) VALUES(%s,%s,%s,%s)",
            (username, email, hashed_password, "user"),
        )

        db.commit()

        flash("Registration successful! Please login.", "success")
        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))

        user = cursor.fetchone()

        if user and (
            check_password_hash(user["password"], password)
            or user["password"] == password
        ):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user.get("role", "user")

            # Upgrade plain-text passwords on successful login.
            if user["password"] == password:
                cursor_update = db.cursor()
                cursor_update.execute(
                    "UPDATE users SET password=%s WHERE id=%s",
                    (generate_password_hash(password), user["id"]),
                )
                db.commit()

            return redirect("/vehicles")

        else:
            flash("Invalid email or password!", "danger")
            return redirect("/login")

    return render_template("login.html")
    
@app.route("/vehicles")
def vehicles():
    vehicle_type = request.args.get("type")
    db = get_db()
    cursor = db.cursor(dictionary=True)

    if vehicle_type in ("car", "bike"):
        cursor.execute("SELECT * FROM vehicles WHERE type=%s", (vehicle_type,))
    else:
        cursor.execute("SELECT * FROM vehicles")

    data = cursor.fetchall()
    return render_template("vehicles.html", vehicles=data, selected_type=vehicle_type)


def _parse_booking_datetimes(form):
    """
    Accept either datetime-local fields or separate date/time fields.
    Returns tuple(start_dt, end_dt).
    """
    start_value = form.get("start_datetime")
    end_value = form.get("end_datetime")

    if start_value and end_value:
        return parse_datetime_local(start_value), parse_datetime_local(end_value)

    start_date = form.get("start_date")
    start_time = form.get("start_time")
    end_date = form.get("end_date")
    end_time = form.get("end_time")

    if not all([start_date, start_time, end_date, end_time]):
        raise ValueError("Please select start and end date/time.")

    return (
        parse_datetime_local(f"{start_date} {start_time}"),
        parse_datetime_local(f"{end_date} {end_time}"),
    )


@app.route("/book/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def book(vehicle_id):
    if request.method == "GET":
        now_value = datetime.now()
        return render_template(
            "booking_form.html",
            service_type="booking",
            vehicle_id=vehicle_id,
            min_date=now_value.strftime("%Y-%m-%d"),
            min_time=now_value.strftime("%H:%M"),
        )

    try:
        start_dt, end_dt = _parse_booking_datetimes(request.form)
    except ValueError:
        flash("Please select valid start and end date/time.", "danger")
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


@app.route("/rent/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def rent(vehicle_id):
    if request.method == "GET":
        now_value = datetime.now()
        return render_template(
            "booking_form.html",
            service_type="rental",
            vehicle_id=vehicle_id,
            min_date=now_value.strftime("%Y-%m-%d"),
            min_time=now_value.strftime("%H:%M"),
        )

    try:
        start_dt, end_dt = _parse_booking_datetimes(request.form)
    except ValueError:
        flash("Please select valid start and end date/time.", "danger")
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


@app.route("/bookings")
@login_required
def bookings():
    user = session["user_id"]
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

    cursor.execute(query, (user,))
    data = cursor.fetchall()

    return render_template("bookings.html", bookings=data)


@app.route("/admin")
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


@app.route("/admin/users")
@admin_required
def admin_users():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email, role FROM users ORDER BY id DESC")
    users = cursor.fetchall()
    return render_template("admin_users.html", users=users)


@app.route("/admin/vehicles", methods=["GET", "POST"])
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


@app.route("/admin/vehicles/edit/<int:vehicle_id>", methods=["GET", "POST"])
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


@app.route("/admin/vehicles/delete/<int:vehicle_id>", methods=["POST"])
@admin_required
def admin_delete_vehicle(vehicle_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM vehicles WHERE id=%s", (vehicle_id,))
    db.commit()
    flash("Vehicle removed successfully.", "success")
    return redirect("/admin/vehicles")


@app.route("/admin/bookings", methods=["GET", "POST"])
@admin_required
def admin_bookings():
    db = get_db()

    if request.method == "POST":
        booking_id = request.form.get("booking_id")
        status = request.form.get("status")
        cursor = db.cursor()
        cursor.execute(
            "UPDATE bookings SET status=%s WHERE id=%s",
            (status, booking_id),
        )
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


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
