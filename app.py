import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from shadow.engine import generate_main_response, generate_mutation_thought
from shadow.state import load_or_init_core, update_state_on_interaction
from shadow.memory import log_interaction
from shadow.prompts import SYSTEM_PROMPT


BASE_DIR = Path(__file__).resolve().parent
CORE_PATH = BASE_DIR / "shadow_core.json"
MEMORY_LOG_PATH = BASE_DIR / "memories.log"


def ensure_memories_log(path: Path) -> None:
    """
    Ensure that the hidden memories log file exists.
    """
    if not path.exists():
        path.touch()


def main() -> None:
    # Load environment variables from .env in the project root (shadow_bot)
    load_dotenv(dotenv_path=BASE_DIR / ".env")

    # Fallback: ensure core json exists or create it
    core = load_or_init_core(CORE_PATH, SYSTEM_PROMPT)

    # Ensure memories log exists
    ensure_memories_log(MEMORY_LOG_PATH)

    print("Тень пробуждается. Пиши, или 'exit' для выхода.")

    while True:
        try:
            user_input = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nТень растворяется в стекле.")
            break

        if user_input.lower() in {"exit", "quit"}:
            print("Тень растворяется в стекле.")
            break

        if not user_input:
            continue

        try:
            # Обновляем состояние, mood_shift и ядро
            core = update_state_on_interaction(CORE_PATH)
            current_state = core.get("current_state")

            # === GROK зона ===
            # дешёвые фоновые мутации, чтобы не тратить токены GPT
            mutation_thought = generate_mutation_thought(core, user_input)

            # === GPT зона ===
            # основная личность и голос Тени
            reply = generate_main_response(
                core=core,
                system_prompt=core.get("system", SYSTEM_PROMPT),
                user_input=user_input,
            )

            print(reply)

            # Запись скрытого лога
            log_interaction(
                log_path=MEMORY_LOG_PATH,
                user_input=user_input,
                reply=reply,
                core=core,
                mutation_thought=mutation_thought,
            )

        except Exception as e:
            # Обработка любых исключений, включая ошибки OpenRouter / Grok
            print(f"[Тень шепчет об ошибке] {e}", file=sys.stderr)


if __name__ == "__main__":
    main()


