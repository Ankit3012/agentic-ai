"""
Fake calendar with the same functions as cal_com.py.
Used when CAL_API_KEY is empty, so you can try the agents without any account.
Free slots: weekdays, 10:00 to 16:00, every hour.
"""
import uuid
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import config

_bookings: dict[str, dict] = {}  # uid -> booking


def get_available_slots(start_date: str, end_date: str) -> str:
    tz = ZoneInfo(config.TIMEZONE)
    taken = {b["start"] for b in _bookings.values()}
    day, last = date.fromisoformat(start_date[:10]), date.fromisoformat(end_date[:10])

    lines = []
    while day <= last:
        if day.weekday() < 5:
            times = []
            for hour in range(10, 17):
                t = datetime(day.year, day.month, day.day, hour, tzinfo=tz).isoformat()
                if t not in taken:
                    times.append(t)
            lines.append(f"{day}: {', '.join(times)}")
        day += timedelta(days=1)
    return "\n".join(lines) or "No free slots in this range."


def list_bookings() -> str:
    if not _bookings:
        return "No upcoming bookings."
    return "\n".join(f"- uid={u} | {b['start']} | {b['name']} <{b['email']}>" for u, b in _bookings.items())


def book_appointment(start: str, name: str, email: str, notes: str = "") -> str:
    start = datetime.fromisoformat(start).astimezone(ZoneInfo(config.TIMEZONE)).isoformat()
    if any(b["start"] == start for b in _bookings.values()):
        return f"Slot {start} is already taken."
    uid = uuid.uuid4().hex[:8]
    _bookings[uid] = {"start": start, "name": name, "email": email, "notes": notes}
    return f"Booked! uid={uid} start={start} (mock calendar)"


def cancel_booking(uid: str, reason: str = "Cancelled by user") -> str:
    if _bookings.pop(uid, None) is None:
        return f"No booking with uid={uid}."
    return f"Cancelled booking {uid} (mock calendar)."
