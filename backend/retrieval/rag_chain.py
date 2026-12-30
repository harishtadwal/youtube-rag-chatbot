
from backend.retrieval.retriever import get_retriever
from backend.retrieval.query_rewriter import rewrite_question

from backend.llm.llm_model import get_llm
from backend.prompts.system_prompt import get_rag_prompt



def format_context(documents):

    context_parts = []
    seen_text = set()

    for document in documents:

        content = document.page_content.strip()

        # Skip empty or duplicate chunks
        if not content or content in seen_text:
            continue

        seen_text.add(content)

        start = document.metadata.get("start_time", "Unknown")
        end = document.metadata.get("end_time", "Unknown")

        text = f"""
Source: YouTube transcript
Timestamp: {start} - {end}

Content:
{content}
"""

        context_parts.append(text)

    return "\n\n".join(context_parts)

def ask_question(
    question: str,
    video_id: str,
    chat_history=None
):

    if chat_history is None:
        chat_history = []

    # Step 1: Rewrite the question using conversation history
    search_query = rewrite_question(
        question,
        chat_history
    )

    print("\nRewritten search query:", search_query)

    # Step 2: Retrieve relevant documents
    retriever = get_retriever(video_id)

    documents = retriever.invoke(search_query)

    if not documents:
        return {
            "answer": "I could not find relevant information in this video.",
            "sources": [],
            "search_query": search_query
        }

    # Step 3: Prepare context
    context = format_context(documents)

    # Step 4: Load prompt and LLM
    prompt = get_rag_prompt()
    llm = get_llm()

    # Step 5: Prepare messages
    messages = prompt.format_messages(
        context=context,
        question=question,
        chat_history=chat_history
    )

    # Step 6: Generate answer
    response = llm.invoke(messages)

    return {
        "answer": response.content,
        "sources": documents,
        "search_query": search_query
    }
