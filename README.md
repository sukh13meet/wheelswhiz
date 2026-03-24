# WheelsWhiz - Vehicle Rental and Booking Web Application

WheelsWhiz is a final-year project web application for online vehicle booking and rental services.
It includes user operations and an admin panel to manage users, vehicles, and bookings.

## Modules Implemented

- User Module
  - Register and login
  - Browse all vehicles or filter by cars/bikes
  - Book vehicles
  - Rent vehicles
  - View booking/rental history
- Car Module
  - Car listing and booking/rental operations
- Bike Module
  - Bike listing and booking/rental operations
- Admin Module
  - View users
  - Add/update/delete vehicles
  - View all booking records
  - Update booking status

## Technologies

- Python (Flask)
- HTML, CSS, Bootstrap
- MySQL

## Database Setup

1. Create and migrate database tables by running `schema.sql`.
2. Update credentials in `db.py` if your MySQL username/password differs.
3. Ensure at least one admin user exists (`role = 'admin'`) to access `/admin`.

## Run Project

```bash
python app.py
```

Open `http://127.0.0.1:5000/` in browser.
