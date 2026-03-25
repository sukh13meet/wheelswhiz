from flask import Blueprint, render_template, request

from db import get_db

vehicles_bp = Blueprint("vehicles", __name__)


@vehicles_bp.route("/vehicles")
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

