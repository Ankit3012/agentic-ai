# Appointment Agents – Supervisor + 2 workers

```
                 You (chat)
                     │
              ┌──────▼──────┐
              │  Supervisor │  LLM decides who works next
              └──┬───────┬──┘
     ┌───────────▼┐     ┌▼────────────┐
     │  Calendar  │     │   Booking   │
     │ (read only)│     │ (book/cancel)│
     └─────┬──────┘     └──────┬──────┘
           └────── Cal.com ────┘   (or a mock calendar if no key)
```

## Files

```
appointment-agents/
├── main.py                  # start here: python main.py
├── config.py                # reads .env
├── llm.py                   # chat() for Claude or Gemini
├── agents/
│   ├── supervisor.py        # decides: calendar_agent / booking_agent / reply_to_user
│   ├── calendar_agent.py    # free slots, list bookings
│   ├── booking_agent.py     # book, cancel
│   └── base_agent.py        # Agent class + tool loop
└── tools/
    ├── calendar_tools.py    # tools agents use (+ y/n confirmation)
    ├── cal_com.py           # real Cal.com API v2 calls
    └── mock_calendar.py     # fake calendar for testing
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env     # add your LLM key (Cal.com optional)
python main.py
```

Without `CAL_API_KEY` it runs on the mock calendar, so you can test straight away.

## Example chat

```
You: what's free tomorrow afternoon?
  [Supervisor] -> calendar_agent: list free slots for 2026-12-22 after 12:00
Assistant: Free tomorrow: 2pm, 3pm, 4pm. Which one?
You: 3pm, I'm Rahul, rahul@example.com
  [Supervisor] -> booking_agent: book 2026-12-22T15:00:00+05:30 for Rahul ...
  ⚠️  Book ... Proceed? (y/n): y
Assistant: Done! Booked for tomorrow 3pm.
```

## Add another worker (e.g. an Email agent)

1. Create `agents/email_agent.py` like the others.
2. Add it to `self.workers` in `supervisor.py` and describe it in the Supervisor's prompt.
