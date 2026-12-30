
from backend.vectorstore.chroma_db import get_vectorstore


def get_retriever(
    video_id: str = None,
    search_type: str = "similarity"
):

    vectorstore = get_vectorstore()

    search_kwargs = {
        "k": 4
    }

    if video_id:
        search_kwargs["filter"] = {
            "video_id": video_id
        }

    if search_type == "mmr":
        search_kwargs["fetch_k"] = 10
        search_kwargs["lambda_mult"] = 0.5

    retriever = vectorstore.as_retriever(
        search_type=search_type,
        search_kwargs=search_kwargs
    )

    return retriever
