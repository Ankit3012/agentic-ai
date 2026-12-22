"""
Real Cal.com calls (API v2). Docs: https://cal.com/docs/api-reference/v2/introduction

Every function returns a plain string so the agent can read it.
"""
import requests

import config

# Cal.com versions each endpoint with this header
SLOTS_VERSION = "2024-09-04"
BOOKINGS_VERSION = "2024-08-13"


def _headers(version: str) -> dict:
    return {
        "Authorization": f"Bearer {config.CAL_API_KEY}",
        "cal-api-version": version,
        "Content-Type": "application/json",
    }


def _call(method: str, path: str, version: str, **kwargs) -> dict:
    resp = requests.request(method, config.CAL_BASE_URL + path, headers=_headers(version), timeout=30, **kwargs)
    if not resp.ok:
        raise RuntimeError(f"Cal.com error {resp.status_code}: {resp.text[:300]}")
    return resp.json()


def get_available_slots(start_date: str, end_date: str) -> str:
    data = _call(
        "GET", "/slots", SLOTS_VERSION,
        params={
            "eventTypeId": config.CAL_EVENT_TYPE_ID,
            "start": start_date,
            "end": end_date,
            "timeZone": config.TIMEZONE,
        },
    )["data"]

    lines = []
    for day, slots in data.items():
        times = [s.get("start") or s.get("time") for s in slots]
        lines.append(f"{day}: {', '.join(times) if times else 'no free slots'}")
    return "\n".join(lines) or "No free slots in this range."


def list_bookings() -> str:
    data = _call("GET", "/bookings", BOOKINGS_VERSION, params={"status": "upcoming"})["data"]
    if not data:
        return "No upcoming bookings."
    return "\n".join(
        f"- uid={b['uid']} | {b.get('title')} | {b['start']} | "
        f"{', '.join(a.get('name', '') for a in b.get('attendees', []))}"
        for b in data
    )


def book_appointment(start: str, name: str, email: str, notes: str = "") -> str:
    body = {
        "start": start,  # ISO 8601, e.g. 2026-12-22T10:00:00+05:30
        "eventTypeId": int(config.CAL_EVENT_TYPE_ID),
        "attendee": {"name": name, "email": email, "timeZone": config.TIMEZONE},
    }
    if notes:
        body["metadata"] = {"notes": notes[:400]}
    b = _call("POST", "/bookings", BOOKINGS_VERSION, json=body)["data"]
    return f"Booked! uid={b['uid']} start={b['start']} status={b.get('status')}"


def cancel_booking(uid: str, reason: str = "Cancelled by user") -> str:
    _call("POST", f"/bookings/{uid}/cancel", BOOKINGS_VERSION, json={"cancellationReason": reason})
    return f"Cancelled booking {uid}."
