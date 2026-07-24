"""スケジュール投稿キュー（data/threads_posts.json）の読み書きヘルパー。"""
import json
import uuid
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
QUEUE_PATH = DATA_DIR / "threads_posts.json"


def load_queue() -> list[dict]:
    if not QUEUE_PATH.exists():
        return []
    return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))


def save_queue(queue: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    QUEUE_PATH.write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")


def add_post(content: str, scheduled_at: datetime, image_path: str | None = None) -> dict:
    queue = load_queue()
    post = {
        "id": str(uuid.uuid4()),
        "content": content,
        "image_path": image_path,
        "scheduled_at": scheduled_at.isoformat(),
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "posted_at": None,
        "error": None,
    }
    queue.append(post)
    save_queue(queue)
    return post


def delete_post(post_id: str) -> None:
    queue = [p for p in load_queue() if p["id"] != post_id]
    save_queue(queue)


def due_posts(now: datetime) -> list[dict]:
    return [
        p for p in load_queue()
        if p["status"] == "pending" and datetime.fromisoformat(p["scheduled_at"]) <= now
    ]


def mark_posted(post_id: str) -> None:
    queue = load_queue()
    for p in queue:
        if p["id"] == post_id:
            p["status"] = "posted"
            p["posted_at"] = datetime.now().isoformat()
    save_queue(queue)


def mark_failed(post_id: str, error: str) -> None:
    queue = load_queue()
    for p in queue:
        if p["id"] == post_id:
            p["status"] = "failed"
            p["error"] = error
    save_queue(queue)
