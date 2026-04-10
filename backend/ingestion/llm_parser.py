"""Use Claude API to extract structured TacticSignals from source text."""
import json
from pathlib import Path
import anthropic
from app.config import settings

PROMPT_PATH = Path(__file__).parent / "prompts" / "tactic_extraction.txt"
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8")


def extract_signals(source_text: str, reservoir_name: str) -> list[dict]:
    """Call Claude Haiku to extract TacticSignal dicts from source text."""
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"Reservoir: {reservoir_name}\n\nSource text:\n{source_text}"
        }],
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else raw
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        signals = json.loads(raw)
        return signals if isinstance(signals, list) else []
    except json.JSONDecodeError as e:
        print(f"  LLM returned invalid JSON: {e}")
        print(f"  Raw response: {raw[:200]}")
        return []
