import re
import html
import unicodedata


def clean_text(text: str) -> str:
    """
    Clean and normalize transcript text.
    """

    text = html.unescape(text)

    text = unicodedata.normalize("NFKC", text)

    text = re.sub(
        r"\[(music|applause|laughter)\]",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"\s+", " ", text)


    text = text.strip()

    return text

def clean_transcript_segments(segments: list) -> list:
    """
    Clean transcript segments while preserving timestamps.
    """

    cleaned_segments = []

    for segment in segments:

        text = clean_text(segment["text"])

        if not text:
            continue

        cleaned_segments.append({
            "text": text,
            "start": segment["start"],
            "duration": segment["duration"]
        })

    return cleaned_segments