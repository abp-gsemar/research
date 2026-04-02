from pathlib import Path
import csv
import re
import os
import requests

INPUT_CSV = "data/youtube_videos.csv"
OUTPUT_DIR = Path("research/youtube-transcripts")
ERROR_CSV = "data/transcript_errors.csv"

SUPADATA_API_KEY = os.getenv("SUPADATA_API_KEY")

def extract_video_id(url: str) -> str:
    patterns = [
        r"v=([a-zA-Z0-9_-]{11})",
        r"youtu\.be/([a-zA-Z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError(f"Invalid URL: {url}")

def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def fetch_transcript(url: str) -> str:
    if not SUPADATA_API_KEY:
        raise RuntimeError("SUPADATA_API_KEY not set")

    res = requests.get(
        "https://api.supadata.ai/v1/transcript",
        params={"url": url},
        headers={"x-api-key": SUPADATA_API_KEY},
        timeout=60
    )
    res.raise_for_status()
    data = res.json()

    if "content" in data:
        return data["content"]

    if "transcript" in data:
        if isinstance(data["transcript"], str):
            return data["transcript"]
        if isinstance(data["transcript"], list):
            return "\n".join([x.get("text", "") for x in data["transcript"]])

    raise RuntimeError("Transcript not found")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
errors = []

with open(INPUT_CSV, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        author = row["author"]
        title = row["video_title"]
        url = row["url"]

        try:
            video_id = extract_video_id(url)
            transcript = fetch_transcript(url)

            author_dir = OUTPUT_DIR / slugify(author)
            author_dir.mkdir(parents=True, exist_ok=True)

            file_path = author_dir / f"{slugify(title)}.md"

            file_path.write_text(f"""---
author: {author}
platform: YouTube
video_title: {title}
url: {url}
video_id: {video_id}
transcript_source: supadata
status: collected
---

## Summary
TODO

## Transcript
{transcript}
""", encoding="utf-8")

            print(f"Saved: {file_path}")

        except Exception as e:
            errors.append({
                "author": author,
                "video_title": title,
                "url": url,
                "error": str(e)
            })

if errors:
    with open(ERROR_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["author", "video_title", "url", "error"])
        writer.writeheader()
        writer.writerows(errors)

print("Done transcripts.")