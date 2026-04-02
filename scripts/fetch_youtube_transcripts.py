from pathlib import Path
import csv
import re
from youtube_transcript_api import YouTubeTranscriptApi

INPUT_CSV = "data/youtube_videos.csv"
OUTPUT_DIR = Path("research/youtube-transcripts")
ERROR_CSV = "data/transcript_errors.csv"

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
            transcript = YouTubeTranscriptApi().fetch(video_id)
            text = "\n".join(chunk["text"] for chunk in transcript)

            author_dir = OUTPUT_DIR / slugify(author)
            author_dir.mkdir(parents=True, exist_ok=True)

            out_file = author_dir / f"{slugify(title)}.md"
            out_file.write_text(
f"""---
author: {author}
platform: YouTube
video_title: {title}
url: {url}
video_id: {video_id}
transcript_source: youtube-transcript-api
status: collected
---

## Summary
TODO

## Transcript
{text}
""",
                encoding="utf-8",
            )
            print(f"Saved: {out_file}")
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