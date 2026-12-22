"""
The tools agents can use. Picks the real Cal.com or the mock calendar automatically.
The docstrings matter: agents read them to know how to call each tool.
"""
import config

if config.USE_MOCK_CALENDAR:
    from tools import mock_calendar as backend
else:
    from tools import cal_com as backend


def _confirm(message: str) -> bool:
    if not config.CONFIRM_ACTIONS:
        return True
    return input(f"\n  ⚠️  {message} Proceed? (y/n): ").strip().lower() == "y"


def _safe(fn, *args, **kwargs) -> str:
    try:
        return fn(*args, **kwargs)
    except Exception as e:  # send errors back to the agent so it can react
        return f"ERROR: {e}"


# ---------- read-only tools (Calendar agent) ----------

def get_available_slots(start_date: str, end_date: str) -> str:
    """Free time slots. Args: start_date, end_date as YYYY-MM-DD."""
    return _safe(backend.get_available_slots, start_date, end_date)


def list_bookings() -> str:
    """Upcoming booked appointments with their uid. No args."""
    return _safe(backend.list_bookings)


# ---------- write tools (Booking agent) ----------

def book_appointment(start: str, name: str, email: str, notes: str = "") -> str:
    """Book a slot. Args: start (exact ISO time from the free slots), name, email, notes (optional)."""
    if not _confirm(f"Book {start} for {name} <{email}>?"):
        return "User declined. Nothing was booked."
    return _safe(backend.book_appointment, start, name, email, notes)


def cancel_booking(uid: str, reason: str = "Cancelled by user") -> str:
    """Cancel a booking. Args: uid (from list_bookings), reason (optional)."""
    if not _confirm(f"Cancel booking {uid}?"):
        return "User declined. Nothing was cancelled."
    return _safe(backend.cancel_booking, uid, reason)
