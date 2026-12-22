"""Worker 1: Calendar agent - only READS the calendar (free slots, existing bookings)."""
from agents.base_agent import Agent
from tools.calendar_tools import get_available_slots, list_bookings

SYSTEM_PROMPT = """You are the Calendar agent.
You can only look at the calendar: find free slots and list existing bookings.
You never book or cancel anything.
Turn words like "tomorrow" or "next Monday" into real dates using the current date.
In your final answer, list the exact slot times (full ISO format) so they can be booked."""


def create_calendar_agent() -> Agent:
    return Agent(
        name="Calendar",
        system_prompt=SYSTEM_PROMPT,
        tools={"get_available_slots": get_available_slots, "list_bookings": list_bookings},
    )
