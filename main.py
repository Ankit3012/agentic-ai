"""
Chat with the appointment assistant:
    python main.py

Try:
    what slots are free tomorrow?
    book 11am for Rahul, rahul@example.com
    show my bookings
    cancel that booking
"""
import config
from agents.supervisor import Supervisor


def main():
    mode = "MOCK calendar (no Cal.com key)" if config.USE_MOCK_CALENDAR else "Cal.com"
    print(f"Appointment assistant | {config.LLM_PROVIDER}:{config.MODEL} | {mode}")
    print("Type 'exit' to quit.\n")

    supervisor = Supervisor()
    while True:
        user = input("You: ").strip()
        if user.lower() in {"exit", "quit"}:
            break
        if not user:
            continue
        print(f"\nAssistant: {supervisor.handle(user)}\n")


if __name__ == "__main__":
    main()
