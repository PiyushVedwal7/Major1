from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, re, requests
from dotenv import load_dotenv

# ---------------- NLTK AUTO FIX ----------------
import nltk
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")
    nltk.download("punkt_tab")

from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

# ---------------------------------------------
load_dotenv()

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

app = Flask(__name__, static_folder="static")
CORS(app)

# ---------------- STORAGE ----------------
COMMENT_CACHE = {}

# ---------------- HELPERS ----------------
def extract_video_id(url):
    m = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url)
    return m.group(1) if m else None

def fetch_comments(video_id, limit=10):
    url = "https://www.googleapis.com/youtube/v3/commentThreads"
    params = {
        "part": "snippet",
        "videoId": video_id,
        "maxResults": limit,
        "textFormat": "plainText",
        "key": YOUTUBE_API_KEY
    }
    r = requests.get(url, params=params, timeout=10)
    data = r.json()

    if "items" not in data:
        return []

    comments = [
        item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        for item in data["items"]
    ]

    COMMENT_CACHE[video_id] = comments
    return comments

def summarize_comments(comments):
    text = " ".join(comments)
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = LsaSummarizer()
    summary = summarizer(parser.document, 3)
    return " ".join(str(s) for s in summary)

def analyze_sentiment(comments):
    pos, neg = 0, 0
    pos_words = ["good", "great", "awesome", "love", "excellent", "amazing"]
    neg_words = ["bad", "terrible", "hate", "worst", "poor"]

    for c in comments:
        t = c.lower()
        if any(w in t for w in pos_words):
            pos += 1
        if any(w in t for w in neg_words):
            neg += 1

    neutral = len(comments) - pos - neg
    return f"""Sentiment Analysis:
Positive: {pos}
Negative: {neg}
Neutral: {neutral}
Total: {len(comments)}"""

# ---------------- API ----------------
@app.route("/command", methods=["POST"])
def command():
    data = request.json or {}
    command_text = data.get("command", "").lower()
    video_url = data.get("video_url", "")

    video_id = extract_video_id(video_url)
    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    comments = COMMENT_CACHE.get(video_id)

    if "fetch" in command_text:
        comments = fetch_comments(video_id)
        return jsonify({
            "text": "\n\n".join(comments[:10]),
            "comments_count": len(comments)
        })

    if comments is None:
        return jsonify({
            "error": "Fetch comments first before summarizing or sentiment"
        }), 400

    if "summarize" in command_text:
        return jsonify({"text": summarize_comments(comments)})

    if "sentiment" in command_text:
        return jsonify({"text": analyze_sentiment(comments)})

    return jsonify({
        "error": "Command not understood. Say: fetch comments, summarize comments, or analyze sentiment."
    })

# ---------------- UI ----------------
@app.route("/")
def home():
    return send_from_directory(app.static_folder, "index.html")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
