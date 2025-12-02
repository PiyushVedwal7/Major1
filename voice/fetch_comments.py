import requests
import re
import json

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}

def _get_initial_data(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"
    r = requests.get(url, headers=HEADERS, timeout=15)

    if r.status_code != 200:
        raise Exception("Failed to load YouTube page")

    m = re.search(r"var ytInitialData = (.*?);\n", r.text)
    if not m:
        raise Exception("ytInitialData not found")

    return json.loads(m.group(1))


def _extract_comments(data, limit=20):
    comments = []

    def walk(o):
        if len(comments) >= limit:
            return

        if isinstance(o, dict):
            if "commentRenderer" in o:
                runs = o["commentRenderer"]["contentText"]["runs"]
                comments.append("".join(r["text"] for r in runs))
            for v in o.values():
                walk(v)

        elif isinstance(o, list):
            for i in o:
                walk(i)

    walk(data)
    return comments


def fetch_comments(video_id, limit=20):
    try:
        data = _get_initial_data(video_id)
        comments = _extract_comments(data, limit)
        if not comments:
            return video_id, ["⚠️ No comments found"]
        return video_id, comments
    except Exception as e:
        return video_id, [f"❌ Error: {str(e)}"]
