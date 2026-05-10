# Phase 6: Memory + Planning

from llm_client import get_llm_response
from tools import check_delivery, check_refund_eligibility
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


# MEMORY (simple dictionary)
conversation_memory = {
    "cake": None,
    "size": None,
    "location": None
}


def load_db():
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory="chroma_db",
        embedding_function=embeddings
    )

    return db


def get_rag_context(query):
    db = load_db()
    results = db.similarity_search(query, k=3)
    return "\n".join([r.page_content for r in results])


def update_memory(user_input):
    text = user_input.lower()

    if "cake" in text:
        conversation_memory["cake"] = user_input

    if "kg" in text:
        conversation_memory["size"] = user_input

    if "kakkanad" in text or "aluva" in text:
        conversation_memory["location"] = user_input


def handle_query(user_input):
    text = user_input.lower()

    update_memory(user_input)

    # TOOL routing
    if ("deliver" in text or "delivery" in text) and conversation_memory["location"]:
        return check_delivery(conversation_memory["location"])

    if "refund" in text or "spoiled" in text or "damage" in text:
        return check_refund_eligibility(user_input)

    # RAG + memory context
    context = get_rag_context(user_input)

    memory_context = f"""
Previous context:
Cake: {conversation_memory['cake']}
Size: {conversation_memory['size']}
Location: {conversation_memory['location']}
"""

    prompt = f"""
You are a cake shop assistant.

Use this context:

{context}

Conversation memory:

{memory_context}

Rules:
- Do not invent cakes
- Do not guess prices
- Use memory if helpful
- Keep response short

Customer:
{user_input}
"""

    return get_llm_response(prompt)


def main():
    print("CakeWalk Assistant (Memory Version)")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("Customer: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        response = handle_query(user_input)

        print("Agent:", response)


if __name__ == "__main__":
    main()