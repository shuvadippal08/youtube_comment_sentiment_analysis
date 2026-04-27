"""
utils/youtube.py
Fetches top-level comments from a YouTube video using the Data API v3.
"""

import os
import re
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


def extract_video_id(url: str) -> str | None:
    """Extract YouTube video ID from various URL formats."""
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"(?:youtu\.be\/)([0-9A-Za-z_-]{11})",
        r"(?:embed\/)([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    # If raw 11-char ID was passed directly
    if re.match(r"^[0-9A-Za-z_-]{11}$", url):
        return url
    return None


def fetch_comments(video_url: str, max_comments: int = 100) -> dict:
    """
    Fetch comments from a YouTube video.

    Returns:
        {
            "video_id": str,
            "video_title": str,
            "channel_title": str,
            "comments": [str, ...],
            "error": str | None
        }
    """
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        return {"error": "YOUTUBE_API_KEY is not configured.", "comments": []}

    video_id = extract_video_id(video_url)
    if not video_id:
        return {"error": "Invalid YouTube URL or video ID.", "comments": []}

    try:
        youtube = build("youtube", "v3", developerKey=api_key)

        # ── Get video metadata ────────────────────────────────────────────
        video_resp = (
            youtube.videos()
            .list(part="snippet,statistics", id=video_id)
            .execute()
        )
        if not video_resp.get("items"):
            return {"error": "Video not found or is private.", "comments": []}

        snippet = video_resp["items"][0]["snippet"]
        video_title = snippet.get("title", "Unknown Title")
        channel_title = snippet.get("channelTitle", "Unknown Channel")
        stats = video_resp["items"][0].get("statistics", {})

        # ── Fetch comments ────────────────────────────────────────────────
        comments = []
        next_page_token = None

        while len(comments) < max_comments:
            batch = min(100, max_comments - len(comments))
            request = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=batch,
                textFormat="plainText",
                order="relevance",
                pageToken=next_page_token,
            )
            response = request.execute()

            for item in response.get("items", []):
                text = (
                    item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                    .strip()
                )
                if text:
                    comments.append(text)

            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break

        return {
            "video_id": video_id,
            "video_title": video_title,
            "channel_title": channel_title,
            "comment_count": stats.get("commentCount", "N/A"),
            "like_count": stats.get("likeCount", "N/A"),
            "view_count": stats.get("viewCount", "N/A"),
            "comments": comments,
            "error": None,
        }

    except HttpError as e:
        if e.resp.status == 403:
            return {
                "error": "Comments are disabled for this video.",
                "comments": [],
            }
        return {"error": f"YouTube API error: {e.reason}", "comments": []}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}", "comments": []}
