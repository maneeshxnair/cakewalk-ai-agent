# Phase 4: RAG-based Cake Assistant

from llm_client import get_llm_response
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


# Load DB
def load_db():
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory="chroma_db",
        embedding_function=embeddings
    )

    return db


def get_rag_response(user_input):
    db = load_db()

    results = db.similarity_search(user_input, k=3)

    context = "\n".join([r.page_content for r in results])

    prompt = f"""
You are a cake shop assistant.

Use ONLY the below cake catalogue data to answer.

Catalogue:
{context}

Rules:
- Do NOT invent cakes
- Do NOT guess prices
- If not found, say "I will check and confirm"
- Keep response short and WhatsApp friendly

Customer:
{user_input}
"""

    return get_llm_response(prompt)


def main():
    print("CakeWalk Assistant (RAG Version)")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("Customer: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        response = get_rag_response(user_input)

        print("Agent:", response)


if __name__ == "__main__":
    main()