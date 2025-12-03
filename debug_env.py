from pathlib import Path

import os
from dotenv import load_dotenv


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    env_path = base_dir / ".env"

    print("Текущая директория скрипта:", base_dir)
    print("Путь к .env:", env_path)
    print(".env существует:", env_path.exists())

    # Явно загружаем .env из корня проекта
    load_dotenv(dotenv_path=env_path)

    value = os.getenv("OPENROUTER_API_KEY")
    print("OPENROUTER_API_KEY (repr):", repr(value))


if __name__ == "__main__":
    main()



