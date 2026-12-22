"""Worker 2: Booking agent - CHANGES the calendar (book, cancel)."""
from agents.base_agent import Agent
from tools.calendar_tools import book_appointment, cancel_booking, list_bookings

SYSTEM_PROMPT = """You are the Booking agent.
You book and cancel appointments.
- To book you need: exact start time, attendee name, attendee email. If any is missing, do NOT guess:
  give a final answer saying what is missing.
- To cancel, use list_bookings to find the right uid if you don't have it.
- Report exactly what happened (booked / cancelled / failed and why)."""


def create_booking_agent() -> Agent:
    return Agent(
        name="Booking",
        system_prompt=SYSTEM_PROMPT,
        tools={
            "book_appointment": book_appointment,
            "cancel_booking": cancel_booking,
            "list_bookings": list_bookings,
        },
    )
