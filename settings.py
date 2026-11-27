"""Настройки и работа с файлом рекордов."""
import json
import os

RECORDS_FILE = "records.json"

DEFAULT_SETTINGS = {
    "speed": 120,        # мс между кадрами
    "field_size": 20,    # количество клеток по стороне
    "cell_size": 25,     # пикселей на клетку
}


def load_records() -> int:
    """Возвращает лучший счёт. При любой ошибке — 0."""
    try:
        if not os.path.exists(RECORDS_FILE):
            return 0
        with open(RECORDS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return int(data.get("best_score", 0))
    except (OSError, ValueError, json.JSONDecodeError):
        return 0


def save_records(score: int) -> None:
    """Сохраняет рекорд, не прерывая игру при ошибке."""
    try:
        with open(RECORDS_FILE, "w", encoding="utf-8") as f:
            json.dump({"best_score": score}, f)
    except OSError:
        pass  # молча игнорируем — игра не должна падать
