import json
from pathlib import Path
from typing import Any, Dict


def _default_core(system_prompt: str) -> Dict[str, Any]:
    states = ["спокойная", "глубинная", "зловещая", "пророческая"]
    return {
        "states": states,
        "current_state": states[0],
        "mood_shift": 0,
        "system": system_prompt,
    }


def load_or_init_core(path: Path, system_prompt: str) -> Dict[str, Any]:
    """
    Загрузить ядро из JSON, при отсутствии или ошибке — создать заново.
    """
    if not path.exists():
        core = _default_core(system_prompt)
        path.write_text(json.dumps(core, ensure_ascii=False, indent=2), encoding="utf-8")
        return core

    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except Exception:  # noqa: BLE001
        core = _default_core(system_prompt)
        path.write_text(json.dumps(core, ensure_ascii=False, indent=2), encoding="utf-8")
        return core

    # Гарантируем обязательные поля
    if "states" not in data or not isinstance(data.get("states"), list):
        data["states"] = ["спокойная", "глубинная", "зловещая", "пророческая"]
    if "current_state" not in data or data["current_state"] not in data["states"]:
        data["current_state"] = data["states"][0]
    if "mood_shift" not in data or not isinstance(data["mood_shift"], int):
        data["mood_shift"] = 0
    if "system" not in data:
        data["system"] = system_prompt

    # Синхронизируем на диск, если что-то меняли
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def update_state_on_interaction(path: Path) -> Dict[str, Any]:
    """
    Алгоритм:
    - mood_shift += 1
    - если mood_shift % 5 == 0 → сменить состояние
    - обновить shadow_core.json
    """
    raw = path.read_text(encoding="utf-8")
    data: Dict[str, Any] = json.loads(raw)

    # mood_shift += 1
    mood_shift = int(data.get("mood_shift", 0)) + 1
    data["mood_shift"] = mood_shift

    # смена состояния раз в 5 обращений
    states = data.get("states") or ["спокойная", "глубинная", "зловещая", "пророческая"]
    current = data.get("current_state") or states[0]

    if states:
        if mood_shift % 5 == 0:
            try:
                idx = states.index(current)
            except ValueError:
                idx = 0
            new_state = states[(idx + 1) % len(states)]
            data["current_state"] = new_state

    # обновляем JSON
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data



