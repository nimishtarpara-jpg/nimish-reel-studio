from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from .config import QUEUE_FILE


def load_items(path: Path = QUEUE_FILE) -> list[dict[str, Any]]:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("[]", encoding="utf-8")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("content/queue.json must contain a JSON array")
    return data


def save_items(items: list[dict[str, Any]], path: Path = QUEUE_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def next_pending(path: Path = QUEUE_FILE) -> dict[str, Any] | None:
    for item in load_items(path):
        if item.get("status", "pending") == "pending":
            return item
    return None


def update_status(item_id: str, status: str, output_path: str = "", path: Path = QUEUE_FILE) -> None:
    items = load_items(path)
    for item in items:
        if item.get("id") == item_id:
            item["status"] = status
            if output_path:
                item["output_path"] = output_path
            break
    else:
        raise KeyError(f"Queue item not found: {item_id}")
    save_items(items, path)
