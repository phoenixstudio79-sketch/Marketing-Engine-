"""Publish generated image Pins directly to Pinterest using image_base64.

No external image host is required. The image bytes are Base64-encoded and sent
inside the Create Pin request.
"""
import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://api.pinterest.com/v5/pins"


class PinterestPublishError(RuntimeError):
    pass


def publish_image_pin(draft, image_path, config):
    pinterest = config.get("pinterest", {})
    if not pinterest.get("enabled", False):
        raise PinterestPublishError(
            "Pinterest publishing is disabled in this project's config."
        )

    token = os.environ.get("PINTEREST_ACCESS_TOKEN", "").strip()
    board_id = (
        os.environ.get("PINTEREST_BOARD_ID", "").strip()
        or str(pinterest.get("board_id", "")).strip()
    )
    if not token:
        raise PinterestPublishError("Missing GitHub secret: PINTEREST_ACCESS_TOKEN.")
    if not board_id:
        raise PinterestPublishError("Missing PINTEREST_BOARD_ID or pinterest.board_id.")

    path = Path(image_path)
    if not path.is_file():
        raise PinterestPublishError(f"Image file not found: {path}")

    image_bytes = path.read_bytes()
    content_type = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    payload = {
        "board_id": board_id,
        "title": draft["pin_title"][:100],
        "description": draft["pin_description"][:800],
        "link": draft.get("destination_url", ""),
        "media_source": {
            "source_type": "image_base64",
            "content_type": content_type,
            "data": base64.b64encode(image_bytes).decode("ascii"),
        },
    }

    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not expose request headers or credentials in logs.
        detail = exc.read().decode("utf-8", errors="replace")[:1500]
        raise PinterestPublishError(
            f"Pinterest API returned HTTP {exc.code}: {detail}"
        ) from None
    except urllib.error.URLError as exc:
        raise PinterestPublishError(
            f"Could not reach Pinterest API: {exc.reason}"
        ) from None

    if not result.get("id"):
        raise PinterestPublishError(
            "Pinterest response did not include a Pin ID: "
            + json.dumps(result, ensure_ascii=False)[:1000]
        )
    return {
        "pin_id": result["id"],
        "created_at": result.get("created_at"),
        "board_id": result.get("board_id", board_id),
        "title": result.get("title", draft["pin_title"]),
        "url": f"https://www.pinterest.com/pin/{result['id']}/",
    }
