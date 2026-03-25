from functools import wraps

from flask import flash, redirect, session


def login_required(view_func):
    """Ensure a logged-in user exists in session."""

    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect("/login")
        return view_func(*args, **kwargs)

    return wrapped_view


def admin_required(view_func):
    """Ensure user has admin role."""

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

