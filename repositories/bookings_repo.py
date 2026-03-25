from datetime import datetime

BLOCKING_STATUSES = ("pending", "confirmed", "completed")


def has_date_overlap(cursor, vehicle_id: int, start_dt: datetime, end_dt: datetime) -> bool:
    """
    Returns True if the vehicle has any non-cancelled booking overlapping the new range.

    Overlap rule (inclusive):
      existing.start_datetime <= new_end_dt AND existing.end_datetime >= new_start_dt
    """

    query = """
        SELECT 1
        FROM bookings
        WHERE vehicle_id=%s
          AND status IN ('pending','confirmed','completed')
          AND start_datetime <= %s
          AND end_datetime >= %s
        LIMIT 1
    """
    cursor.execute(query, (vehicle_id, end_dt, start_dt))
    return cursor.fetchone() is not None


def create_booking(
    cursor,
    user_id: int,
    vehicle_id: int,
    booking_type: str,
    start_dt: datetime,
    end_dt: datetime,
    total_amount,
    status: str = "pending",
) -> None:
    query = """
        INSERT INTO bookings(
            user_id, vehicle_id, booking_type, status,
            start_datetime, end_datetime, total_amount
        ) VALUES(%s,%s,%s,%s,%s,%s,%s)
    """
    cursor.execute(query, (user_id, vehicle_id, booking_type, status, start_dt, end_dt, total_amount))


def list_user_bookings(cursor, user_id: int):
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
    return cursor.fetchall()


def list_admin_bookings(cursor):
    query = """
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
        ORDER BY bookings.start_datetime DESC
    """
    cursor.execute(query)
    return cursor.fetchall()

