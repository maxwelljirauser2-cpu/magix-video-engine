
import json
import sys
import os
from pathlib import Path
from datetime import datetime, timezone

QUEUE_FILE = Path("publishing_queue.json")
STORYBOARD_FILE = Path("storyboard.json")
RESULT_FILE = Path("facebook_publish_result.json")

TRANSITIONS = {
    "pending": {"processing"},
    "processing": {"rendered", "failed"},
    "rendered": {"published", "failed", "verification_pending"},
    "verification_pending": {"published", "failed"},
    "failed": {"pending"},
    "published": set()
}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def update_queue(new_status):

    if new_status not in TRANSITIONS:
        raise ValueError(f"Invalid status: {new_status}")

    queue = json.loads(
        QUEUE_FILE.read_text(encoding="utf-8")
    )

    storyboard = json.loads(
        STORYBOARD_FILE.read_text(encoding="utf-8")
    )

    queue_id = storyboard["queue_id"]

    matches = [
        item for item in queue["queue"]
        if item["id"] == queue_id
    ]

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected exactly one entry for {queue_id}"
        )

    lesson = matches[0]
    old_status = lesson["status"]

    print(f"Queue ID: {queue_id}")
    print(f"Topic: {lesson['topic']}")
    print(f"Current status: {old_status}")
    print(f"Requested status: {new_status}")

    if old_status == new_status:
        print("Queue already has requested status.")
        return

    if new_status not in TRANSITIONS.get(old_status, set()):
        raise RuntimeError(
            f"Invalid transition: "
            f"{old_status} -> {new_status}"
        )

    if new_status == "published":

        if not RESULT_FILE.exists():
            raise RuntimeError(
                "Facebook publishing result is missing."
            )

        result = json.loads(
            RESULT_FILE.read_text(encoding="utf-8")
        )

        if result.get("queue_id") != queue_id:
            raise RuntimeError(
                "Publishing result queue ID mismatch."
            )

        if result.get("status") != "published":
            raise RuntimeError(
                "Facebook publication is not confirmed."
            )

        if not result.get("video_id"):
            raise RuntimeError(
                "Facebook video ID is missing."
            )

        lesson["facebook_video_id"] = result["video_id"]
        lesson["facebook_reel_url"] = result.get("reel_url")
        lesson["published_at"] = utc_now()

    if new_status == "processing":

        lesson["processing_started_at"] = utc_now()
        lesson["github_run_id"] = os.environ.get(
            "GITHUB_RUN_ID", ""
        )

        lesson["attempts"] = lesson.get("attempts", 0) + 1

    elif new_status == "rendered":

        lesson["rendered_at"] = utc_now()

    elif new_status == "failed":

        lesson["failed_at"] = utc_now()

    elif new_status == "verification_pending":

        lesson["verification_pending_at"] = utc_now()

    lesson["status"] = new_status
    lesson["updated_at"] = utc_now()

    temporary_file = QUEUE_FILE.with_suffix(".tmp")

    temporary_file.write_text(
        json.dumps(
            queue,
            indent=2,
            ensure_ascii=False
        ) + "\n",
        encoding="utf-8"
    )

    temporary_file.replace(QUEUE_FILE)

    print(
        f"Queue updated: "
        f"{queue_id} | {old_status} -> {new_status}"
    )


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python update_queue.py <status>")
        sys.exit(1)

    try:
        update_queue(sys.argv[1])

    except Exception as error:
        print(f"QUEUE UPDATE ERROR: {error}")
        sys.exit(1)
