"""
The Supervisor: talks to the user and decides which worker agent to call.

Each step the Supervisor LLM replies with JSON:
  {"next": "calendar_agent", "task": "..."}   -> run that worker with this task
  {"next": "booking_agent",  "task": "..."}
  {"next": "reply_to_user",  "message": "..."} -> answer the user, wait for their next message

It keeps the whole conversation, so the user can say "book the 11am one" later.
"""
import config
from agents.base_agent import now_str, parse_json
from agents.booking_agent import create_booking_agent
from agents.calendar_agent import create_calendar_agent
from llm import chat

SYSTEM_PROMPT = """You are the Supervisor of an appointment assistant.
You don't touch the calendar yourself. You manage two workers:

- calendar_agent: checks free slots and lists existing bookings (read only)
- booking_agent: books or cancels appointments

How to work:
- Decide which worker to call, give it a clear, complete task (dates, times, name, email, uid...).
- Usually check free slots with calendar_agent before booking.
- If you need info from the user (which slot, their name/email), ask them with reply_to_user.
- When the request is handled, tell the user the result with reply_to_user.

Current date/time: {now} (timezone {tz}).

Reply ONLY with one JSON object:
  {{"next": "calendar_agent", "task": "..."}}
  {{"next": "booking_agent", "task": "..."}}
  {{"next": "reply_to_user", "message": "..."}}
"""


class Supervisor:
    def __init__(self, max_steps: int = 6):
        self.workers = {
            "calendar_agent": create_calendar_agent(),
            "booking_agent": create_booking_agent(),
        }
        self.history: list[dict] = []  # full conversation, kept between user messages
        self.max_steps = max_steps

    def handle(self, user_message: str) -> str:
        self.history.append({"role": "user", "content": user_message})
        system = SYSTEM_PROMPT.format(now=now_str(), tz=config.TIMEZONE)

        for _ in range(self.max_steps):
            reply = chat(system, self.history)
            self.history.append({"role": "assistant", "content": reply})

            decision = parse_json(reply)
            if decision is None:  # plain text -> just say it to the user
                return reply

            nxt = decision.get("next")

            if nxt == "reply_to_user":
                return decision.get("message", "")

            if nxt in self.workers:
                task = decision.get("task", "")
                print(f"  [Supervisor] -> {nxt}: {task}")
                result = self.workers[nxt].run(task)
                self.history.append({"role": "user", "content": f"[{nxt} result]\n{result}"})
            else:
                self.history.append({"role": "user", "content": f"Invalid 'next': {nxt}. Use the JSON format."})

        return "Sorry, I couldn't finish that. Could you rephrase?"
