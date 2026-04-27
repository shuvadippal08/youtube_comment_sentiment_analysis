"""
app.py – YouTube Sentiment Analyser using Azure AI Text Analytics
Flask entry-point: defines all routes.
"""

import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

from utils.youtube import fetch_comments


# ── Bootstrap ────────────────────────────────────────────────────────────────

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")


# ── Azure Sentiment Client ───────────────────────────────────────────────────

def get_text_analytics_client():
    """
    Create and return Azure Text Analytics client
    using endpoint + key from .env
    """
    endpoint = os.getenv("AZURE_LANGUAGE_ENDPOINT")
    key = os.getenv("AZURE_LANGUAGE_KEY")

    if not endpoint or not key:
        raise ValueError(
            "Azure credentials missing. "
            "Please set AZURE_LANGUAGE_ENDPOINT and AZURE_LANGUAGE_KEY in .env"
        )

    credential = AzureKeyCredential(key)

    client = TextAnalyticsClient(
        endpoint=endpoint,
        credential=credential
    )

    return client


def analyze_sentiment(comments):
    """
    Analyze YouTube comments using Azure AI Text Analytics

    Azure Free Tier often allows:
    Max 10 documents per request

    So we send comments in batches of 10
    """

    try:
        client = get_text_analytics_client()

        all_results = []
        batch_size = 10

        # ── Batch processing ───────────────────────────────────────────
        for i in range(0, len(comments), batch_size):
            batch = comments[i:i + batch_size]

            response = client.analyze_sentiment(batch)

            for doc in response:
                all_results.append(doc)

        # ── Final result processing ────────────────────────────────────
        results = []

        positive = 0
        negative = 0
        neutral = 0
        mixed = 0

        for idx, doc in enumerate(all_results):

            # Error case fix
            if doc.is_error:
                results.append({
                    "text": comments[idx],
                    "sentiment": "neutral",
                    "scores": {
                        "positive": 0,
                        "neutral": 100,
                        "negative": 0
                    },
                    "error": True
                })
                continue

            sentiment = doc.sentiment

            if sentiment == "positive":
                positive += 1

            elif sentiment == "negative":
                negative += 1

            elif sentiment == "neutral":
                neutral += 1

            elif sentiment == "mixed":
                mixed += 1

            # Main fix: comment → text, score → scores
            results.append({
                "text": comments[idx],
                "sentiment": sentiment,
                "scores": {
                    "positive": round(
                        doc.confidence_scores.positive * 100, 1
                    ),
                    "neutral": round(
                        doc.confidence_scores.neutral * 100, 1
                    ),
                    "negative": round(
                        doc.confidence_scores.negative * 100, 1
                    )
                }
            })

        total = len(comments)

        # Summary keys fix for frontend compatibility
        summary = {
            "total": total,
            "positive": positive,
            "negative": negative,
            "neutral": neutral,
            "mixed": mixed,

            "positive_pct": round(
                (positive / total) * 100, 1
            ),

            "negative_pct": round(
                (negative / total) * 100, 1
            ),

            "neutral_pct": round(
                (neutral / total) * 100, 1
            ),

            "mixed_pct": round(
                (mixed / total) * 100, 1
            )
        }

        return {
            "summary": summary,
            "results": results
        }

    except Exception as e:
        return {
            "error": str(e)
        }


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Render the main analysis page."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    POST JSON:
    {
        "url": "<youtube-url>",
        "max_comments": 100
    }

    Returns:
    - video metadata
    - per-comment sentiments
    - summary stats
    """

    data = request.get_json(force=True, silent=True) or {}

    video_url = (data.get("url") or "").strip()

    max_comments = int(
        data.get("max_comments")
        or os.getenv("MAX_COMMENTS", 100)
    )

    # Clamp between 10 and 500
    max_comments = max(10, min(max_comments, 500))

    if not video_url:
        return jsonify({
            "error": "Please provide a YouTube URL."
        }), 400

    # ── 1. Fetch comments from YouTube ────────────────────────────────

    yt = fetch_comments(
        video_url,
        max_comments=max_comments
    )

    if yt.get("error"):
        return jsonify({
            "error": yt["error"]
        }), 422

    comments = yt["comments"]

    if not comments:
        return jsonify({
            "error": "No comments found for this video."
        }), 422

    # ── 2. Azure Sentiment Analysis ───────────────────────────────────

    analysis = analyze_sentiment(comments)

    if analysis.get("error"):
        return jsonify({
            "error": analysis["error"]
        }), 500

    # ── 3. Final JSON Response ────────────────────────────────────────

    return jsonify({
        "video": {
            "id": yt["video_id"],
            "title": yt["video_title"],
            "channel": yt["channel_title"],
            "view_count": yt.get("view_count", "N/A"),
            "like_count": yt.get("like_count", "N/A"),
            "comment_count": yt.get("comment_count", "N/A"),
        },
        "summary": analysis["summary"],
        "results": analysis["results"]
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "ok"
    })


# ── Dev Server ───────────────────────────────────────────────────────────────

if __name__ == "__main__":

    debug = os.getenv(
        "FLASK_DEBUG",
        "True"
    ).lower() in ("1", "true", "yes")

    app.run(
        debug=debug,
        host="0.0.0.0",
        port=5000
    )