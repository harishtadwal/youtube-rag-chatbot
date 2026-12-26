import re
from urllib.parse import urlparse, parse_qs


def extracted_video_id(url: str) -> str:
 
    parsed_url = urlparse(url.strip())

    hostname = parsed_url.hostname or ""

    if hostname in ("youtu.be", "www.youtu.be"):
        video_id = parsed_url.path.strip("/")


    elif hostname in (
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "youtube-nocookie.com",
        "www.youtube-nocookie.com"
    ):

        if parsed_url.path == "/watch":
            video_id = parse_qs(parsed_url.query).get("v", [""])[0]

        else:
            match = re.match(
                r"^/(shorts|embed|live)/([^/]+)",
                parsed_url.path
            )

            video_id = match.group(2) if match else ""

    else:
        raise ValueError("Invalid Youtube URL")


    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Invalid Youtube video ID")


    return video_id


#Transcript extraction

from youtube_transcript_api import YouTubeTranscriptApi


def fetch_transcript(video_id: str):

    youtube_api = YouTubeTranscriptApi()

    transcript = youtube_api.fetch(
        video_id,
        languages=["en"]
    )

    transcript_data = transcript.to_raw_data()

    cleaned_transcript = []

    for segment in transcript_data:

        cleaned_transcript.append({"text": segment["text"],
                                  "start": segment["start"],
                                  "duration": segment["duration"]
                                  })

    return cleaned_transcript


# save the transcript as JSON

import json
from pathlib import Path


def save_transcript(video_id, transcript_data):

    output_dir = Path("data/transcripts")
    output_dir.mkdir(parents=True, exist_ok=True)


    file_path = output_dir / f"{video_id}.json"

    with open(file_path, "w", encoding="utf-8") as file:

        json.dump(
            transcript_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return file_path