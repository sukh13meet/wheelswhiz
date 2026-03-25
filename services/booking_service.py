from datetime import datetime
from decimal import Decimal

from repositories.bookings_repo import create_booking, has_date_overlap


def parse_datetime_local(value: str) -> datetime:
    """
    Parse HTML datetime-local value like '2026-03-26T10:30'
    into a naive Python datetime.
    """

    # datetime-local uses 'T' separator without timezone.
    value = value.replace("T", " ")
    # Support both 'YYYY-MM-DD HH:MM' and 'YYYY-MM-DD HH:MM:SS'
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError("Invalid date/time format.")


def create_date_range_booking(
    cursor,
    user_id: int,
    vehicle_id: int,
    booking_type: str,
    start_dt: datetime,
    end_dt: datetime,
) -> None:
    now = datetime.now()
    if start_dt < now:
        raise ValueError("Start date/time cannot be in the past.")

    if start_dt > end_dt:
        raise ValueError("End date/time must be after or equal to start.")

    if booking_type not in ("booking", "rental"):
        raise ValueError("Invalid booking type.")

    cursor.execute("SELECT price_per_day FROM vehicles WHERE id=%s", (vehicle_id,))
    vehicle = cursor.fetchone()
    if not vehicle:
        raise ValueError("Vehicle not found.")

    # mysql-connector returns tuple or dict depending on cursor type.
    price_per_day = vehicle["price_per_day"] if isinstance(vehicle, dict) else vehicle[0]

    # Inclusive days: calendar day span + 1
    start_date = start_dt.date()
    end_date = end_dt.date()
    total_days = (end_date - start_date).days + 1

    total_amount = (Decimal(total_days) * Decimal(str(price_per_day))).quantize(Decimal("0.01"))

    if has_date_overlap(cursor, vehicle_id, start_dt, end_dt):
        raise ValueError("Vehicle not available for selected dates/time range.")

    # Insert booking with pending status (admin can update later).
    create_booking(
        cursor=cursor,
        user_id=user_id,
        vehicle_id=vehicle_id,
        booking_type=booking_type,
        start_dt=start_dt,
        end_dt=end_dt,
        total_amount=total_amount,
        status="pending",
    )

