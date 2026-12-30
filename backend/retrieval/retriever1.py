from backend.vectorstore.chroma_db import get_vectorstore



def get_retriever(video_id: str = None):


    vectorstore = get_vectorstore()

    search_kwargs = {"k": 4}

    if video_id:
        search_kwargs["filter"] = {
            "video_id": video_id
        }

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs
    )


    return retriever