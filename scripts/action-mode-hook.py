"""Load Action Mode before a local UserPromptSubmit reaches the model."""

import hashlib
import json
from pathlib import Path
import re
import sys


START = re.compile(r"\A\s*(?:please[ \t]+)?turn[ \t]+on[ \t]+action[ \t-]+mode(?=[.!?\n]|\s*\Z)", re.I)
STOP = re.compile(r"\A\s*(?:please[ \t]+)?(?:stop[ \t]+action[ \t-]+mode|normal[ \t]+mode)(?=[.!?\n]|\s*\Z)", re.I)


def handle(event, directory):
    """Return hook output. The installed skill and state live beside the helper."""
    prompt = event["prompt"]
    session = hashlib.sha256(event["session_id"].encode("utf-8")).hexdigest()
    state = directory / "sessions" / session
    try:
        if STOP.match(prompt):
            state.unlink(missing_ok=True)
            context = "Action mode is off. Confirm in one line and return to normal style."
        elif START.match(prompt) or state.is_file():
            path = directory / "SKILL.md"
            skill = path.read_text(encoding="utf-8")
            if not skill.startswith("---\nname: action-mode\n") or len(skill.encode()) > 12000:
                raise ValueError(f"{path} is invalid or too large")
            state.parent.mkdir(exist_ok=True)
            state.touch()
            context = f"Action mode is active. The hook read the full skill at {path}.\n\n{skill}"
        else:
            return {}
    except (OSError, ValueError) as error:
        return {"decision": "block", "reason": f"Action mode could not be applied: {error}"}
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": context}}


if __name__ == "__main__":
    print(json.dumps(handle(json.load(sys.stdin), Path(__file__).resolve().parent)))
