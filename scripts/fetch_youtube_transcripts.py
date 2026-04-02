import os
import csv
import re
from pathlib import Path

import requests

INPUT_CSV = "data/youtube_videos.csv"
OUTPUT_DIR = Path("research/other/youtube-metadata")
ERROR_CSV = "data/youtube_metadata_errors.csv"
API_KEY = os.getenv("AIzaSyAT6J9Bh7GazRR4qPgHUI2z32aHm51zVZg")

def extract_video_id(url: str) -> str:
    patterns = [
        r"v=([a-zA-Z0-9_-]{11})",
        r"youtu\.be/([a-zA-Z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError(f"Could not parse video id from: {url}")

def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def fetch_video_metadata(video_id: str) -> dict:
    if not API_KEY:
        raise RuntimeError("YOUTUBE_API_KEY is not set")

    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "snippet,statistics,contentDetails",
        "id": video_id,
        "key": API_KEY,
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    data = response.json()

    items = data.get("items", [])
    if not items:
        raise RuntimeError(f"No metadata found for video_id={video_id}")

    item = items[0]
    snippet = item.get("snippet", {})
    statistics = item.get("statistics", {})
    content_details = item.get("contentDetails", {})

    return {
        "title": snippet.get("title", ""),
        "channel_title": snippet.get("channelTitle", ""),
        "published_at": snippet.get("publishedAt", ""),
        "description": snippet.get("description", ""),
        "tags": snippet.get("tags", []),
        "view_count": statistics.get("viewCount", ""),
        "like_count": statistics.get("likeCount", ""),
        "comment_count": statistics.get("commentCount", ""),
        "duration": content_details.get("duration", ""),
    }

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
errors = []

with open(INPUT_CSV, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        author = row["author"]
        video_title = row["video_title"]
        url = row["url"]

        try:
            video_id = extract_video_id(url)
            meta = fetch_video_metadata(video_id)

            author_dir = OUTPUT_DIR / slugify(author)
            author_dir.mkdir(parents=True, exist_ok=True)

            out_file = author_dir / f"{slugify(video_title)}.md"
            out_file.write_text(
f"""---
author: {author}
platform: YouTube
video_title: {video_title}
url: {url}
video_id: {video_id}
metadata_source: YouTube Data API v3
status: collected
---

## Metadata
- Title: {meta["title"]}
- Channel: {meta["channel_title"]}
- Published at: {meta["published_at"]}
- Duration: {meta["duration"]}
- Views: {meta["view_count"]}
- Likes: {meta["like_count"]}
- Comments: {meta["comment_count"]}

## Tags
{", ".join(meta["tags"]) if meta["tags"] else "No tags available"}

## Description
{meta["description"]}
""",
                encoding="utf-8",
            )
            print(f"Saved: {out_file}")

        except Exception as e:
            errors.append({
                "author": author,
                "video_title": video_title,
                "url": url,
                "error": str(e),
            })

if errors:
    with open(ERROR_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["author", "video_title", "url", "error"],
        )
        writer.writeheader()
        writer.writerows(errors)

print("Done.")