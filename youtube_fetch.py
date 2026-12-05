import html
import json
import re
from urllib.parse import urlencode
from urllib.request import urlopen


def search_youtube(topic, api_key):
    params = urlencode({
        "part": "snippet", "type": "video", "maxResults": 12,
        "q": f"{topic} tutorial", "safeSearch": "strict", "key": api_key,
    })
    with urlopen(f"https://www.googleapis.com/youtube/v3/search?{params}", timeout=8) as response:
        max_bytes = 512 * 1024
        raw = response.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("YouTube response exceeded the maximum size")
    payload = json.loads(raw)
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise ValueError("YouTube returned an unexpected response")
    videos = []
    seen = set()
    for item in payload["items"][:12]:
        if not isinstance(item, dict):
            continue
        identifier_data = item.get("id")
        snippet = item.get("snippet")
        if not isinstance(identifier_data, dict) or not isinstance(snippet, dict):
            continue
        identifier = identifier_data.get("videoId")
        title = snippet.get("title")
        description = snippet.get("description")
        if (not isinstance(identifier, str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", identifier)
                or identifier in seen or not isinstance(title, str) or not title.strip()):
            continue
        seen.add(identifier)
        videos.append({
            "title": html.unescape(title), "url": f"https://www.youtube.com/watch?v={identifier}",
            "topics": html.unescape(description) if isinstance(description, str) else "",
        })
    return videos
