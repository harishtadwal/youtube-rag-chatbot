import json

from pathlib import Path
from langchain_core.documents import Document

from backend.ingestion.text_cleaner import clean_transcript_segments


def load_transcript_json(video_id: str) -> list:
    """
    Load the saved transcript JSON file.
    """


    file_path = Path("data/transcripts") / f"{video_id}.json"


    if not file_path.exists():
        raise FileNotFoundError(
            f"Transcript not found: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        transcript = json.load(file)

    return transcript


def create_documents(
        transcript: list,
        video_id: str,
        block_size: int = 2500
) -> list:  
    """
    Convert cleaned transcript segments into
    timestamp-aware Langchain Documents.
    """

    cleaned_segments = clean_transcript_segments(transcript)

    documents = []

    current_segments = []
    current_length = 0

    def save_block():

        if not current_segments:
            return

        page_content_parts = []
        segment_map = []
        position = 0

        for segment in current_segments:
            text = segment["text"]

            segment_map.append({
                "char_start": position,
                "char_end": position + len(text),
                "start": segment["start"],
                "end": segment["start"] + segment["duration"]
            })

            page_content_parts.append(text)
            position += len(text) + 1


        page_content = " ".join(page_content_parts)


        document = Document(
            page_content=page_content,
            metadata={
                "video_id": video_id,
                "source": "youtube",
                "segment_map": json.dumps(segment_map)
            }
        )


        documents.append(document)


    for segment in cleaned_segments:

        text = segment["text"]

        if current_length + len(text) > block_size:

            save_block()

            current_segments = []
            current_length = 0

        current_segments.append(segment)

        current_length += len(text) + 1

    save_block()

    return documents


def load_youtube_documents(video_id: str) -> list:

    """
    Complete document loading pipeline.
    """


    transcript = load_transcript_json(video_id)

    documents = create_documents(
        transcript,
        video_id
    )

    return documents

