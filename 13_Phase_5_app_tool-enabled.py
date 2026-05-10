# Phase 5: Tool + RAG Agent

from llm_client import get_llm_response
from tools import check_delivery, check_refund_eligibility
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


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


def handle_query(user_input):
    text = user_input.lower()

    # --- TOOL ROUTING LOGIC ---

    # Delivery tool (with safeguard)
    if ("deliver" in text or "delivery" in text) and any(
        loc in text for loc in ["kakkanad", "aluva", "edappally"]
    ):
        return check_delivery(user_input)

    # Refund tool
    if "refund" in text or "spoiled" in text or "damage" in text:
        return check_refund_eligibility(user_input)

    # --- OTHERWISE USE RAG ---
    context = get_rag_context(user_input)

    prompt = f"""
You are a cake shop assistant.

Use ONLY the below data:

{context}

Rules:
- Do not invent cakes
- Do not guess prices
- If not found, say "I will check and confirm"
- Keep response short and friendly

Customer:
{user_input}
"""

    return get_llm_response(prompt)


def main():
    print("CakeWalk Assistant (Tool + RAG Version)")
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