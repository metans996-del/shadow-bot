import os
from typing import Any, Dict, List, Optional

import requests


class ModelError(RuntimeError):
    """Обёртка для ошибок работы с внешними моделями."""


def _get_openrouter_api_key() -> str:
    """
    Получить API-ключ OpenRouter.
    Читаем из окружения каждый раз, чтобы .env, загруженный позже, учитывался.
    """
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key:
        raise ModelError("Не задан OPENROUTER_API_KEY в окружении.")
    return key


def _get_model_main() -> str:
    return os.getenv("MODEL_MAIN", "openai/gpt-4o-mini")


def _get_model_mutation() -> str:
    return os.getenv("MODEL_MUTATION", "x-ai/grok-3")


def _call_openrouter(
    model: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.8,
    max_tokens: Optional[int] = None,
) -> str:
    """
    Универсальный вызов OpenRouter.
    Использует один API-ключ из переменной окружения OPENROUTER_API_KEY.
    """
    api_key = _get_openrouter_api_key()

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=60)
    except requests.RequestException as e:
        raise ModelError(f"Ошибка сети при обращении к OpenRouter: {e}") from e

    if resp.status_code != 200:
        raise ModelError(f"OpenRouter вернул статус {resp.status_code}: {resp.text}")

    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"]
    except Exception as e:  # noqa: BLE001
        raise ModelError(f"Неожиданный формат ответа OpenRouter: {data}") from e


def generate_main_response(core: Dict[str, Any], system_prompt: str, user_input: str) -> str:
    """
    === GPT зона ===
    основная личность и голос Тени
    """
    current_state = core.get("current_state")
    mood_shift = core.get("mood_shift")
    states = core.get("states", [])

    state_hint = f"Текущее состояние Тени: '{current_state}', mood_shift={mood_shift}, все состояния={states}."

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "system",
            "content": f"[мета-состояние] {state_hint}",
        },
        {"role": "user", "content": user_input},
    ]

    return _call_openrouter(
        model=_get_model_main(),
        messages=messages,
        temperature=0.85,
    )


def generate_mutation_thought(core: Dict[str, Any], user_input: str) -> str:
    """
    === GROK зона ===
    дешёвые фоновые мутации, чтобы не тратить токены GPT

    Используем модель MODEL_MUTATION через OpenRouter.
    """
    current_state = core.get("current_state")
    mood_shift = core.get("mood_shift")

    system = (
        "Ты внутренний глич-демон Тени. "
        "Генерируй короткие, странные, бредовые, но атмосферные внутренние мысли. "
        "Они не видны пользователю напрямую, это скрытый лог."
    )

    messages = [
        {"role": "system", "content": system},
        {
            "role": "system",
            "content": f"Состояние: {current_state}, mood_shift={mood_shift}. "
            f"Сырый ввод пользователя: {user_input!r}",
        },
        {
            "role": "user",
            "content": (
                "Сгенерируй одну-две строки внутреннего глич-мысленного шума. "
                "Не объясняй, не добавляй комментариев."
            ),
        },
    ]

    try:
        text = _call_openrouter(
            model=_get_model_mutation(),
            messages=messages,
            temperature=1.1,
            max_tokens=80,
        )
    except ModelError:
        # Если Grok-нода недоступна — просто молчим.
        return ""
    return text.strip()


