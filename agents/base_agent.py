"""
The Agent class that the worker agents are built from.

The loop:
  1. Agent gets a task.
  2. LLM replies with JSON, either
       {"action": "<tool_name>", "args": {...}}   -> we run the tool, send back the result
       {"action": "final", "answer": "..."}       -> done
  3. Repeat until "final" or max_steps.
"""
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import config
from llm import chat

TOOL_INSTRUCTIONS = """
Current date/time: {now} (timezone {tz}).

Tools you can use:
{tool_list}

Reply ONLY with one JSON object, nothing else:
  {{"action": "<tool_name>", "args": {{...}}}}
or when finished:
  {{"action": "final", "answer": "<your answer>"}}
"""


def now_str() -> str:
    return datetime.now(ZoneInfo(config.TIMEZONE)).strftime("%A %Y-%m-%d %H:%M")


class Agent:
    def __init__(self, name: str, system_prompt: str, tools: dict, max_steps: int = 6):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools  # {"tool_name": python_function}
        self.max_steps = max_steps

    def run(self, task: str) -> str:
        tool_list = "\n".join(f"- {n}: {fn.__doc__}" for n, fn in self.tools.items())
        system = self.system_prompt + TOOL_INSTRUCTIONS.format(
            now=now_str(), tz=config.TIMEZONE, tool_list=tool_list
        )
        messages = [{"role": "user", "content": task}]

        for _ in range(self.max_steps):
            reply = chat(system, messages)
            messages.append({"role": "assistant", "content": reply})

            data = parse_json(reply)
            if data is None:
                return reply  # plain text -> treat as the answer

            action = data.get("action")
            if action == "final":
                return data.get("answer", "")

            if action in self.tools:
                args = data.get("args") or {}
                print(f"    [{self.name}] -> {action}({args})")
                try:
                    result = self.tools[action](**args)
                except TypeError as e:
                    result = f"ERROR: wrong arguments: {e}"
            else:
                result = f"Unknown tool '{action}'. Use one of {list(self.tools)} or 'final'."

            messages.append({"role": "user", "content": f"Tool result:\n{result}"})

        return "I ran out of steps before finishing."


def parse_json(text: str) -> dict | None:
    """Pull the first {...} block out of the reply."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        data = json.loads(text[start : end + 1])
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None
