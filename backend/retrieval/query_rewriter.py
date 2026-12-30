
from langchain_core.prompts import ChatPromptTemplate

from backend.llm.llm_model import get_llm


def rewrite_question(question: str, chat_history: list):

    if not chat_history:
        return question

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            Rewrite the latest user question as a standalone
            question using the conversation history.

            Rules:
            1. Resolve references such as it, this, that and they.
            2. Preserve the original meaning.
            3. Do not answer the question.
            4. Return only the rewritten question.
            """
        ),
        (
            "human",
            """
            Conversation history:
            {chat_history}

            Latest question:
            {question}
            """
        )
    ])

    llm = get_llm()

    messages = prompt.format_messages(
        chat_history=chat_history,
        question=question
    )

    response = llm.invoke(messages)

    return response.content.strip()
