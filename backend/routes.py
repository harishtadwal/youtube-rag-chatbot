from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.ingestion.transcript import (
    extracted_video_id,
    fetch_transcript,
    save_transcript
)

from backend.ingestion.document_loader import (
    load_youtube_documents
)

from backend.ingestion.text_splitter import (
    split_documents
)

from backend.vectorstore.chroma_db import (
    get_vectorstore
)

from backend.retrieval.rag_chain import ask_question

router = APIRouter()


class IngestRequest(BaseModel):
    video_url: str

class ChatRequest(BaseModel):
    video_id: str
    question: str = Field(min_length=1, max_length=2000)


@router.get("/api/health")
def health_check():
    return {
        "status": "success",
        "message": "YouTube RAG backend is running"
    }


@router.post("/api/ingest")
def ingest_video(request: IngestRequest):

    try:
        video_id = extracted_video_id(request.video_url)

        transcript = fetch_transcript(video_id)

        save_transcript(video_id, transcript)

        documents = load_youtube_documents(video_id)

        chunks = split_documents(documents)

        if not chunks:

            raise HTTPException(
                status_code=400,
                detail="No transcript chunks were generated"
            )

        vectorstore = get_vectorstore()

        vectorstore.add_documents(chunks)


        return {
            "status": "success",
            "video_id": video_id,
            "chunks_stored": len(chunks),
            "message": "Video processed successfully"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/api/chat")
def chat(request: ChatRequest):

    try:
        result = ask_question(
            question=request.question,
            video_id=request.video_id
        )


        sources = []


        for document in result["sources"]:
            sources.append({
                "content": document.page_content,
                "start_time": document.metadata.get("start_time"),
                "end_time": document.metadata.get("end_time"),
            })


        return {
            "status": "success",
            "answer": result["answer"],
            "search_query": result.get("search_query"),
            "sources": sources
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )