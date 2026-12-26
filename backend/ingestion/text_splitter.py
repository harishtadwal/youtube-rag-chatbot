
import json

from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_text_splitter():
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""],
        length_function=len,
        add_start_index=True
    )

    return splitter


def split_documents(documents):
    splitter = create_text_splitter()

    chunks = splitter.split_documents(documents)

    for chunk in chunks:

        # Get chunk's character positions
        chunk_start = chunk.metadata["start_index"]
        chunk_end = chunk_start + len(chunk.page_content)

        # Get original transcript segment positions
        segment_map = json.loads(
            chunk.metadata["segment_map"]
        )

        # Find transcript segments belonging to this chunk
        matching_segments = [
            segment for segment in segment_map
            if (
                segment["char_end"] > chunk_start
                and segment["char_start"] < chunk_end
            )
        ]

        if matching_segments:
            chunk.metadata["start_time"] = matching_segments[0]["start"]
            chunk.metadata["end_time"] = matching_segments[-1]["end"]

        # Remove temporary metadata
        chunk.metadata.pop("segment_map", None)

    return chunks
