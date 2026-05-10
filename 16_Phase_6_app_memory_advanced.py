# Phase 6 Advanced: Memory + RAG + Tools (Final Stable Version with Order State)

from llm_client import get_llm_response
from tools import check_delivery, check_refund_eligibility
from entity_extractor import extract_entities
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


# ---------------- MEMORY ----------------
conversation_memory = {
    "cake": None,
    "size": None,
    "location": None,
    "order_confirmed": False
}


# ---------------- LOAD LOCATION DB ----------------
def load_locations():
    with open("serviceable_locations.txt", "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f.readlines() if line.strip()]


SERVICEABLE_LOCATIONS = load_locations()


# ---------------- VECTOR DB ----------------
def load_db():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    db = Chroma(
        persist_directory="chroma_db",
        embedding_function=embeddings
    )

    return db


def get_rag_context(query):
    db = load_db()
    results = db.similarity_search(query, k=3)
    return "\n".join([r.page_content for r in results])


# ---------------- MEMORY UPDATE ----------------
def update_memory_with_llm(user_input):
    entities = extract_entities(user_input)

    if entities.get("cake"):
        conversation_memory["cake"] = entities["cake"]

    if entities.get("size"):
        conversation_memory["size"] = entities["size"]

    if entities.get("location"):
        loc = entities["location"].lower()

        for area in SERVICEABLE_LOCATIONS:
            if area in loc:
                conversation_memory["location"] = area


def reset_memory():
    conversation_memory["cake"] = None
    conversation_memory["size"] = None
    conversation_memory["location"] = None
    conversation_memory["order_confirmed"] = False


# ---------------- MAIN HANDLER ----------------
def handle_query(user_input):
    text = user_input.lower().strip()

    # Reset memory if customer starts a new order
    if text in ["new order", "start again", "reset"]:
        reset_memory()
        return "Sure, Starting fresh. What cake would you like?"

    # Update memory using LLM extraction
    update_memory_with_llm(user_input)

    # Refund / complaint tool
    if "refund" in text or "spoiled" in text or "damage" in text or "damaged" in text:
        return check_refund_eligibility(user_input)

    # Delivery tool
    if conversation_memory["location"] and (
        any(word in text for word in ["deliver", "delivery", "send"])
        or text in SERVICEABLE_LOCATIONS
        or any(area in text for area in SERVICEABLE_LOCATIONS)
    ):
        return check_delivery(conversation_memory["location"])

    # Final state: order already confirmed and location is available
    if conversation_memory["order_confirmed"] and conversation_memory["location"]:
        return "Your order is confirmed and delivery is available 👍 We'll proceed with this."

    # Confirmation intent before order is confirmed
    if (
        conversation_memory["cake"]
        and conversation_memory["size"]
        and not conversation_memory["order_confirmed"]
        and text in ["yes", "ok", "okay", "sure", "confirm", "yes please"]
    ):
        conversation_memory["order_confirmed"] = True

        return f"""Great,

Your order for {conversation_memory['cake']} ({conversation_memory['size']}) is confirmed.

Please share delivery location if you want delivery."""

    # Smart memory response
    if (
        conversation_memory["cake"]
        and conversation_memory["size"]
        and any(word in text for word in ["cake", "order", "book"])
    ):
        return f"""Got it,

{conversation_memory['cake']} in {conversation_memory['size']} is available.

Would you like delivery?"""

    # RAG fallback
    context = get_rag_context(user_input)

    memory_context = f"""
Cake: {conversation_memory['cake']}
Size: {conversation_memory['size']}
Location: {conversation_memory['location']}
Order Confirmed: {conversation_memory['order_confirmed']}
"""

    prompt = f"""
You are a cake shop assistant.

Use this catalogue data:

{context}

Conversation memory:

{memory_context}

Rules:
- Do not invent cakes
- Do not guess prices
- If not found, say "I will check and confirm"
- Keep answer short and WhatsApp friendly
- If customer says yes/ok but order details are incomplete, ask the next missing detail

Customer:
{user_input}
"""

    return get_llm_response(prompt)


# ---------------- MAIN LOOP ----------------
def main():
    print("CakeWalk Assistant (Advanced Memory - Final Stable)")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("Customer: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye!")
            break

        response = handle_query(user_input)
        print("Agent:", response)


if __name__ == "__main__":
    main()