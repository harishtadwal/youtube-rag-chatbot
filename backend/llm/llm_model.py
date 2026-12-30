import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def get_llm():

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing in .env")

    if not model_name:
        raise ValueError("GROQ_MODEL is missing in .env")

    llm = ChatGroq(
        model = model_name,
        temperature=0,
        api_key=api_key
    )


    return llm