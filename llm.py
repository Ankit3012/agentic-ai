"""One function, chat(), that talks to the LLM. Agents never touch the SDKs directly."""
import config

_client = None


def _get_client():
    global _client
    if _client is not None:
        return _client

    if config.LLM_PROVIDER == "anthropic":
        if not config.ANTHROPIC_API_KEY:
            raise RuntimeError("ANTHROPIC_API_KEY is missing in .env")
        import anthropic
        _client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    elif config.LLM_PROVIDER == "gemini":
        if not config.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is missing in .env")
        from google import genai
        _client = genai.Client(api_key=config.GEMINI_API_KEY)

    else:
        raise RuntimeError(f"Unknown LLM_PROVIDER: {config.LLM_PROVIDER} (use 'anthropic' or 'gemini')")

    return _client


def chat(system: str, messages: list[dict]) -> str:
    """
    system:   the agent's instructions
    messages: [{"role": "user" | "assistant", "content": "..."}]
    returns:  the model's reply as plain text
    """
    client = _get_client()

    if config.LLM_PROVIDER == "anthropic":
        resp = client.messages.create(
            model=config.MODEL,
            max_tokens=2000,
            system=system,
            messages=messages,
        )
        return resp.content[0].text

    # gemini: roles are "user" and "model", text goes inside "parts"
    from google.genai import types
    contents = [
        {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
        for m in messages
    ]
    resp = client.models.generate_content(
        model=config.MODEL,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=system),
    )
    return resp.text or ""
