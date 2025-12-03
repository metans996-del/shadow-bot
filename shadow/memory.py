import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


def log_interaction(
    log_path: Path,
    user_input: str,
    reply: str,
    core: Dict[str, Any],
    mutation_thought: Optional[str] = None,
) -> None:
    """
    Запись скрытого журнала.
    Формат: по одной JSON-строке на событие.
    """
    event = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "user_input": user_input,
        "reply": reply,
        "state": {
            "current_state": core.get("current_state"),
            "mood_shift": core.get("mood_shift"),
            "states": core.get("states"),
        },
        "mutation": mutation_thought or "",
    }

    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")



