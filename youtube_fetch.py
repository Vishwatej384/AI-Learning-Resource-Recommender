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
        payload = json.load(response)
    videos = []
    seen = set()
    for item in payload.get("items", []):
        identifier = item.get("id", {}).get("videoId", "")
        title = item.get("snippet", {}).get("title", "")
        if title and re.fullmatch(r"[A-Za-z0-9_-]{11}", identifier) and identifier not in seen:
            seen.add(identifier)
            videos.append({
                "title": html.unescape(title), "url": f"https://www.youtube.com/watch?v={identifier}",
                "topics": html.unescape(item["snippet"].get("description", "")),
            })
    return videos
