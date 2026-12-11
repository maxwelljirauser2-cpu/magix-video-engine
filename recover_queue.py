
import json
import os
import subprocess
from pathlib import Path
from datetime import datetime, timezone

QUEUE_FILE = Path("publishing_queue.json")
STORYBOARD_FILE = Path("storyboard.json")
RESULT_FILE = Path("facebook_publish_result.json")


def git(*args):
    return subprocess.check_output(
        ["git", *args],
        text=True
    )


def recover():

    storyboard = json.loads(
        STORYBOARD_FILE.read_text(encoding="utf-8")
    )

    queue_id = storyboard["queue_id"]
    run_id = os.environ.get("GITHUB_RUN_ID", "")

    git("fetch", "origin", "main")

    queue = json.loads(
        git("show", "origin/main:publishing_queue.json")
    )

    matches = [
        item for item in queue["queue"]
        if item["id"] == queue_id
    ]

    if len(matches) != 1:
        raise RuntimeError("Invalid queue entry.")

    lesson = matches[0]

    print(f"Recovering lesson: {queue_id}")
    print(f"Current status: {lesson['status']}")

    if lesson["status"] == "published":
        print("Lesson already published. No recovery needed.")
        return

    if str(lesson.get("github_run_id", "")) != run_id:
        print("Lesson belongs to another workflow run.")
        return

    if lesson["status"] not in {
        "processing", "rendered", "verification_pending"
    }:
        print("No recovery required.")
        return

    receipt_path = f"publishing_receipts/{queue_id}.json"

    receipt_exists = git(
        "ls-tree", "-r", "--name-only",
        "origin/main", "--", receipt_path
    ).strip()

    receipt = None

    if receipt_exists:
        receipt = json.loads(
            git("show", f"origin/main:{receipt_path}")
        )

    # Prefer local result when available because it
    # may contain a more recent Facebook status.

    if RESULT_FILE.exists():
        local_result = json.loads(
            RESULT_FILE.read_text(encoding="utf-8")
        )

        if local_result.get("queue_id") != queue_id:
            raise RuntimeError("Local receipt queue ID mismatch.")

        if receipt and (
            receipt.get("video_id")
            != local_result.get("video_id")
        ):
            raise RuntimeError("Facebook video ID mismatch.")

        if not receipt or receipt.get("status") != "published":
            receipt = local_result

    now = datetime.now(timezone.utc).isoformat()

    if receipt:

        if receipt.get("queue_id") != queue_id:
            raise RuntimeError("Receipt queue ID mismatch.")

        if not receipt.get("video_id"):
            raise RuntimeError("Receipt video ID missing.")

        lesson["facebook_video_id"] = receipt["video_id"]

        if receipt.get("status") == "published":

            lesson["status"] = "published"
            lesson["published_at"] = now
            lesson["facebook_reel_url"] = receipt.get(
                "reel_url"
            )

            print("Confirmed publication recovered.")

        else:

            lesson["status"] = "verification_pending"
            lesson["verification_pending_at"] = now
            lesson["recovery_reason"] = (
                "Facebook upload exists. "
                "Verify before retrying."
            )

            print("Facebook verification required.")

    else:

        lesson["status"] = "failed"
        lesson["failed_at"] = now
        lesson["recovery_reason"] = (
            "Workflow failed without a saved Facebook receipt."
        )

        print("Lesson marked as failed.")

    lesson["updated_at"] = now

    # Start from the latest repository commit so that
    # unrelated queue changes are not overwritten.

    git("checkout", "--detach", "origin/main")

    QUEUE_FILE.write_text(
        json.dumps(
            queue,
            indent=2,
            ensure_ascii=False
        ) + "\n",
        encoding="utf-8"
    )

    git("add", str(QUEUE_FILE))

    if receipt:
        path = Path(receipt_path)
        path.parent.mkdir(exist_ok=True)

        path.write_text(
            json.dumps(receipt, indent=2) + "\n",
            encoding="utf-8"
        )

        git("add", str(path))

    changes = subprocess.run(
        ["git", "diff", "--cached", "--quiet"]
    )

    if changes.returncode == 0:
        print("No changes required.")
        return

    if changes.returncode != 1:
        raise RuntimeError("Unable to inspect Git changes.")

    git(
        "commit", "-m",
        f"Recover {queue_id}: {lesson['status']}"
    )

    git("push", "origin", "HEAD:main")

    print(f"Recovery completed: {lesson['status']}")


if __name__ == "__main__":
    recover()
