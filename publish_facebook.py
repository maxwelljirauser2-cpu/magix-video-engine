
import os
import json
import time
import sys
import subprocess
from pathlib import Path
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# ==========================================
# CONFIGURATION
# ==========================================

PAGE_ID = os.environ.get("FACEBOOK_PAGE_ID")
TOKEN = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN")

API_VERSION = os.environ.get(
    "FACEBOOK_API_VERSION", "v24.0"
)

GRAPH_URL = f"https://graph.facebook.com/{API_VERSION}"

VIDEO_FILE = Path("magix_v4_final.mp4")
STORYBOARD_FILE = Path("storyboard.json")
RESULT_FILE = Path("facebook_publish_result.json")


# ==========================================
# API HELPER
# ==========================================

def api_request(url, method="GET", data=None,
                headers=None, timeout=60):

    request = Request(
        url,
        data=data,
        headers=headers or {},
        method=method
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)

    except HTTPError as error:
        try:
            details = json.loads(error.read()).get("error", {})
        except Exception:
            details = {}

        raise RuntimeError(
            f"Facebook HTTP error {error.code}; "
            f"API code: {details.get('code')}; "
            f"Subcode: {details.get('error_subcode')}"
        ) from None

    except URLError:
        raise RuntimeError(
            "Facebook API network error."
        ) from None


def graph_post(endpoint, parameters):

    return api_request(
        f"{GRAPH_URL}/{endpoint}",
        method="POST",
        data=urlencode(parameters).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type":
                "application/x-www-form-urlencoded"
        }
    )


def graph_get(endpoint, parameters):

    query = urlencode(parameters)

    return api_request(
        f"{GRAPH_URL}/{endpoint}?{query}",
        headers={
            "Authorization": f"Bearer {TOKEN}"
        }
    )



def save_result(result):

    # Save local publishing result
    RESULT_FILE.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8"
    )

    # Persistent receipts directory
    receipt_dir = Path("publishing_receipts")
    receipt_dir.mkdir(exist_ok=True)

    queue_id = result["queue_id"]
    receipt_file = receipt_dir / f"{queue_id}.json"

    receipt_file.write_text(
        json.dumps(result, indent=2) + "\n",
        encoding="utf-8"
    )

    # Persist receipt to GitHub
    subprocess.run(
        ["git", "add", str(receipt_file)],
        check=True
    )

    changes = subprocess.run(
        ["git", "diff", "--cached", "--quiet"]
    )

    if changes.returncode == 0:
        return

    if changes.returncode != 1:
        raise RuntimeError("Unable to check Git changes.")

    subprocess.run(
        [
            "git", "commit", "-m",
            f"Facebook receipt: {queue_id} - "
            f"{result['status']}"
        ],
        check=True
    )

    subprocess.run(
        ["git", "push", "origin", "HEAD:main"],
        check=True
    )

    print(
        f"Persistent receipt saved: "
        f"{queue_id} - {result['status']}"
    )



# ==========================================
# MAIN PUBLISHING FUNCTION
# ==========================================

def publish_reel():

    print("=" * 50)
    print("MAGIX FACEBOOK REEL PUBLISHER")
    print("=" * 50)

    if not PAGE_ID or not TOKEN:
        raise RuntimeError("Facebook credentials missing.")

    if not VIDEO_FILE.is_file():
        raise RuntimeError("Generated video not found.")

    if not STORYBOARD_FILE.is_file():
        raise RuntimeError("Storyboard not found.")

    if RESULT_FILE.exists():
        raise RuntimeError(
            "Publishing result already exists. "
            "Check the previous upload before retrying."
        )

    storyboard = json.loads(
        STORYBOARD_FILE.read_text(encoding="utf-8")
    )

    queue_id = storyboard["queue_id"]

    
    # Check persistent publishing receipt

    subprocess.run(
        ["git", "fetch", "origin", "main"],
        check=True
    )

    receipt_path = f"publishing_receipts/{queue_id}.json"

    existing_receipt = subprocess.run(
        [
            "git", "show",
            f"origin/main:{receipt_path}"
        ],
        capture_output=True,
        text=True
    )

    if existing_receipt.returncode == 0:

        previous = json.loads(existing_receipt.stdout)

        print("Existing Facebook publishing receipt found.")
        print("Previous status:", previous.get("status"))
        print("Facebook Video ID:", previous.get("video_id"))

        raise RuntimeError(
            f"Publishing blocked for {queue_id}. "
            "Review the existing receipt before retrying."
        )

    # Distinguish missing receipt from other Git errors
    tree = subprocess.check_output(
        [
            "git", "ls-tree", "-r", "--name-only",
            "origin/main", "--", receipt_path
        ],
        text=True
    )

    if tree.strip():
        raise RuntimeError(
            "Existing receipt could not be read."
        )

    
    title = storyboard["topic"]

    facebook = storyboard["facebook"]
    caption = facebook["caption"]
    hashtags = facebook["hashtags"]

    description = (
        caption.strip()
        + "\n\n"
        + " ".join(hashtags)
    )

    video_size = VIDEO_FILE.stat().st_size

    print(f"Queue ID: {queue_id}")
    print(f"Title: {title}")
    print(f"Video size: {video_size / 1048576:.2f} MB")

    # Verify destination Page

    page = graph_get("me", {"fields": "id,name"})

    if str(page.get("id")) != PAGE_ID:
        raise RuntimeError("Facebook Page mismatch.")

    print(f"Destination: {page.get('name')}")

    # ======================================
    # STAGE 1 - INITIALIZE UPLOAD
    # ======================================

    print("\n[1/4] Initializing Reel upload...")

    session = graph_post(
        "me/video_reels",
        {"upload_phase": "start"}
    )

    video_id = session.get("video_id")
    upload_url = session.get("upload_url")

    if not video_id or not upload_url:
        raise RuntimeError("Upload initialization failed.")

    parsed_url = urlparse(upload_url)

    if (
        parsed_url.scheme != "https"
        or parsed_url.hostname != "rupload.facebook.com"
    ):
        raise RuntimeError("Unexpected upload URL.")

    result = {
        "queue_id": queue_id,
        "title": title,
        "video_id": video_id,
        "status": "initialized"
    }

    save_result(result)

    print(f"Facebook Video ID: {video_id}")

    # ======================================
    # STAGE 2 - UPLOAD VIDEO
    # ======================================

    print("\n[2/4] Uploading video...")

    upload_result = api_request(
        upload_url,
        method="POST",
        data=VIDEO_FILE.read_bytes(),
        headers={
            "Authorization": f"OAuth {TOKEN}",
            "offset": "0",
            "file_size": str(video_size),
            "Content-Type": "application/octet-stream"
        },
        timeout=300
    )

    if upload_result.get("success") is not True:
        raise RuntimeError("Video upload failed.")

    result["status"] = "uploaded"
    save_result(result)

    print("Video uploaded successfully.")

    # ======================================
    # STAGE 3 - PUBLISH REEL
    # ======================================

    print("\n[3/4] Requesting Reel publication...")

    result["status"] = "publishing_requested"
    save_result(result)

    publish_result = graph_post(
        "me/video_reels",
        {
            "upload_phase": "finish",
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "title": title,
            "description": description
        }
    )

    if publish_result.get("success") is not True:
        raise RuntimeError("Publishing request failed.")

    result["status"] = "processing"
    result["post_id"] = publish_result.get("post_id")
    save_result(result)

    print("Facebook accepted publishing request.")

    # ======================================
    # STAGE 4 - VERIFY PUBLICATION
    # ======================================

    print("\n[4/4] Verifying publishing status...")

    for attempt in range(30):

        response = graph_get(
            video_id,
            {"fields": "status"}
        )

        status = response.get("status", {})

        video_status = status.get("video_status", "")
        publishing = status.get("publishing_phase", {})
        publish_status = publishing.get("publish_status", "")

        print(
            f"Attempt {attempt + 1}: "
            f"Video={video_status}, "
            f"Publishing={publish_status}"
        )

        if publish_status == "published":

            result["status"] = "published"
            result["reel_url"] = (
                f"https://www.facebook.com/reel/{video_id}"
            )

            save_result(result)

            print("\nREEL PUBLISHED SUCCESSFULLY!")
            print(result["reel_url"])

            return

        if (
            video_status in {
                "error", "upload_failed", "expired"
            }
            or publish_status == "error"
            or publishing.get("status") == "error"
            or status.get(
                "processing_phase", {}
            ).get("status") == "error"
        ):
            result["status"] = "failed"
            save_result(result)

            raise RuntimeError(
                "Facebook reported a publishing failure."
            )

        time.sleep(10)

    result["status"] = "verification_pending"
    save_result(result)

    raise RuntimeError(
        "Publication could not be confirmed. "
        "Check Facebook before retrying."
    )


if __name__ == "__main__":

    try:
        publish_reel()

    except Exception as error:
        print(f"\nPUBLISHING ERROR: {error}")
        sys.exit(1)
