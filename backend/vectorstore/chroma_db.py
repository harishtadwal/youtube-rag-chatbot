from langchain_chroma import Chroma


from backend.embeddings.embedding_model import (
    get_embedding_model
)



def get_vectorstore():

    embedding_model = get_embedding_model()


    vectorstore = Chroma(
        collection_name="youtube_transcripts",
        embedding_function=embedding_model,
        persist_directory="data/chroma_db"
    )

    return vectorstore


def store_documents(chunks):


    vectorstore = get_vectorstore()

    vectorstore.add_documents(chunks)

    return vectorstore