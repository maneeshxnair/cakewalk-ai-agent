from llm_client import get_llm_response
from tools import check_delivery, check_refund_eligibility
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from difflib import get_close_matches
import re
import time
from datetime import datetime
import sys


LOCATIONS = []
CAKES = {}


memory = {
    "cake": None,
    "size": None,
    "location": None,
    "customer_name": None,
    "phone": None,
    "order_confirmed": False,
    "completed": False,
    "complaint_mode": False,
    "complaint_issue": None,
    "proof_available": None,
    "retry_count": {
        "phone": 0,
        "name": 0,
        "size": 0
    }
}


preferences = {
    "response_style": "normal"
}


def log_startup_error(error):
    with open("agent_logs.txt", "a", encoding="utf-8") as f:
        f.write(f"Time: {datetime.now()}\n")
        f.write("Stage: STARTUP\n")
        f.write(f"Error: {str(error)}\n")
        f.write("-" * 50 + "\n")


def initialize_app():
    global LOCATIONS, CAKES

    try:
        LOCATIONS = load_locations()
        CAKES = load_cakes_from_txt()

        if not CAKES:
            raise ValueError("No cakes loaded from cake_catalogue.txt.")

    except Exception as e:
        log_startup_error(e)
        print("Startup error:", str(e))
        print("Please check required files and restart the app.")
        sys.exit(1)


def normalize(text):
    return (
        text.lower()
        .replace("cake", "")
        .replace("-", " ")
        .replace("—", " ")
        .replace("rs.", "")
        .replace("rs", "")
        .replace("₹", "")
        .strip()
    )


def load_locations():
    with open("serviceable_locations.txt", "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]


def load_cakes_from_txt():
    cakes = {}

    with open("cake_catalogue.txt", "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    for line in lines:
        if " - " in line:
            name, details = line.split(" - ", 1)
            cakes[normalize(name)] = {
                "name": name.strip(),
                "details": details.strip()
            }

    return cakes


def load_db():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return Chroma(persist_directory="chroma_db", embedding_function=embeddings)


def get_rag_context(query):
    db = load_db()
    results = db.similarity_search(query, k=5)
    return "\n".join([r.page_content for r in results])


def find_cake(text):
    text_norm = normalize(text)

    for cake_key in sorted(CAKES.keys(), key=len, reverse=True):
        if cake_key in text_norm:
            return CAKES[cake_key]

    matches = get_close_matches(text_norm, CAKES.keys(), n=1, cutoff=0.65)
    if matches:
        return CAKES[matches[0]]

    return None


def find_size(text):
    text = text.lower().strip()
    text = text.replace("grams", "g")
    text = text.replace("gram", "g")
    text = text.replace("gm", "g")
    text = text.replace("kgs", "kg")
    text = text.replace("kilograms", "kg")
    text = text.replace("kilogram", "kg")
    text = text.replace(" ", "")

    if "1kg" in text or "1000g" in text:
        return "1kg"

    if "500g" in text or "halfkg" in text or "0.5kg" in text:
        return "500g"

    return None


def find_location(text):
    text = text.lower().strip()

    for loc in LOCATIONS:
        if loc in text:
            return loc

    matches = get_close_matches(text, LOCATIONS, n=1, cutoff=0.7)
    if matches:
        return matches[0]

    return None


def is_exact_cake_or_location_or_size(text):
    text_norm = normalize(text)
    text_lower = text.lower().strip()

    for cake_key in CAKES.keys():
        if cake_key == text_norm:
            return True

    if find_size(text):
        return True

    for loc in LOCATIONS:
        if loc == text_lower:
            return True

    return False


def update_memory(user_input):
    text = user_input.strip()

    # Prevent customer names like "Manu" from being fuzzy-matched as cake names.
    cake_locked = memory["cake"] and memory["size"] and not memory["order_confirmed"]

    if not cake_locked:
        cake = find_cake(text)
        if cake:
            memory["cake"] = cake["name"]

    size = find_size(text)
    if size:
        memory["size"] = size

    location = find_location(text)
    if location:
        memory["location"] = location


def update_customer_details(user_input):
    text = user_input.strip()
    text_lower = text.lower()

    if is_exact_cake_or_location_or_size(text):
        return

    phone_match = re.search(r"\b[6-9]\d{9}\b", text)
    if phone_match:
        memory["phone"] = phone_match.group()
        memory["retry_count"]["phone"] = 0
        return

    if memory["customer_name"]:
        return

    if "name is" in text_lower:
        memory["customer_name"] = text.split("is")[-1].strip()
        return

    if text_lower.startswith("i am ") or text_lower.startswith("i'm "):
        memory["customer_name"] = text.split(" ", 2)[-1].strip()
        return

    words = text.split()

    if (
        not memory["phone"]
        and 1 <= len(words) <= 3
        and all(word.replace(".", "").isalpha() for word in words)
        and (memory["complaint_mode"] or (memory["cake"] and memory["size"]))
    ):
        memory["customer_name"] = text
        return


def ask_for_phone():
    return "Please share a valid 10-digit phone number for the order."


def reset_memory():
    memory["cake"] = None
    memory["size"] = None
    memory["location"] = None
    memory["customer_name"] = None
    memory["phone"] = None
    memory["order_confirmed"] = False
    memory["completed"] = False
    memory["complaint_mode"] = False
    memory["complaint_issue"] = None
    memory["proof_available"] = None
    memory["retry_count"] = {
        "phone": 0,
        "name": 0,
        "size": 0
    }


def get_selected_cake_details():
    if not memory["cake"]:
        return None

    cake_key = normalize(memory["cake"])
    cake = CAKES.get(cake_key)

    if cake:
        return cake["details"]

    return None


def get_selected_cake_price():
    details = get_selected_cake_details()

    if not details or not memory["size"]:
        return None

    details_clean = details.lower()
    details_clean = details_clean.replace("gm", "g")
    details_clean = details_clean.replace("grams", "g")
    details_clean = details_clean.replace("gram", "g")
    details_clean = details_clean.replace("rs.", "rs")
    details_clean = details_clean.replace("₹", "rs")

    if memory["size"] == "500g":
        match = re.search(r"500g\s*rs\s*\.?\s*(\d+)", details_clean)
        if match:
            return match.group(1)

    if memory["size"] == "1kg":
        match = re.search(r"1kg\s*rs\s*\.?\s*(\d+)", details_clean)
        if match:
            return match.group(1)

    return None


def capture_feedback(user_input):
    text = user_input.lower()

    if "short" in text:
        preferences["response_style"] = "short"
        return "Responses will be kept short."

    if "detailed" in text:
        preferences["response_style"] = "detailed"
        return "Responses will be more detailed."

    return None


def list_popular_cakes(limit=8):
    cake_list = list(CAKES.values())[:limit]

    if preferences["response_style"] == "short":
        names = [cake["name"] for cake in cake_list]
        return "Available cakes: " + ", ".join(names)

    response = "Here are some available cake options:\n"

    for cake in cake_list:
        response += f"- {cake['name']}: {cake['details']}\n"

    response += "Please tell me which cake you would like."
    return response

def redact_sensitive_data(text):
    if text is None:
        return None

    text = str(text)

    # Redact phone numbers: 10 digit Indian mobile numbers
    text = re.sub(r"\b[6-9]\d{9}\b", "[REDACTED_PHONE]", text)

    # Redact possible passwords / secrets
    text = re.sub(
        r"(?i)(password|pwd|passcode|otp|pin)\s*[:=]?\s*\S+",
        r"\1 [REDACTED_SECRET]",
        text
    )

    # Redact customer name if captured
    if memory.get("customer_name"):
        text = text.replace(memory["customer_name"], "[REDACTED_NAME]")

    # Redact location if captured
    if memory.get("location"):
        text = text.replace(memory["location"], "[REDACTED_LOCATION]")
        text = text.replace(memory["location"].title(), "[REDACTED_LOCATION]")

    return text

def log_event(user_input, response, latency, error=None):
    safe_user_input = redact_sensitive_data(user_input)
    safe_response = redact_sensitive_data(response)
    safe_error = redact_sensitive_data(error)

    with open("agent_logs.txt", "a", encoding="utf-8") as f:
        f.write(f"Time: {datetime.now()}\n")
        f.write(f"User: {safe_user_input}\n")
        f.write(f"Response: {safe_response}\n")
        f.write(f"Latency: {latency:.2f} seconds\n")
        if safe_error:
            f.write(f"Error: {safe_error}\n")
        f.write("-" * 50 + "\n")


def is_complaint_request(text):
    complaint_words = [
        "refund",
        "spoiled",
        "spoilt",
        "damaged",
        "damage",
        "replacement",
        "complaint",
        "bad cake",
        "cake is spoiled"
    ]

    return any(word in text for word in complaint_words)


def handle_complaint_flow(user_input):
    text = user_input.lower().strip()

    update_customer_details(user_input)

    if not memory["customer_name"]:
        return "Please share the name used for the order."

    if not memory["phone"]:
        return "Please share the phone number used while placing the order."

    cake_before = memory["cake"]
    update_memory(user_input)

    if not memory["cake"]:
        return "Please share which cake was ordered."

    if cake_before is None and memory["cake"]:
        return "Please briefly describe the issue with the cake."

    if not memory["complaint_issue"]:
        memory["complaint_issue"] = user_input
        return "Do you have a photo or video of the issue?"

    if memory["proof_available"] is None:
        if any(word in text for word in ["photo", "video", "proof", "yes"]):
            memory["proof_available"] = True
        elif "no" in text:
            memory["proof_available"] = False
        else:
            return "Do you have a photo or video of the issue?"

    memory["complaint_mode"] = False
    return (
        "Your complaint has been recorded. "
        "The owner will review it and contact you on your registered phone number."
    )


def handle_query(user_input):
    text = user_input.lower().strip()

    if text in ["reset", "start again", "new order"]:
        reset_memory()
        return "Starting fresh. What cake would you like?"

    if text in ["thanks", "thank you"]:
        if memory["completed"]:
            return "Thank you. Your order will be processed."
        return "You are welcome."

    feedback = capture_feedback(user_input)
    if feedback:
        return feedback

    if is_complaint_request(text) and not memory["complaint_mode"]:
        memory["complaint_mode"] = True
        memory["complaint_issue"] = None
        memory["proof_available"] = None
        return "Please share the name used for the order."

    if memory["complaint_mode"]:
        return handle_complaint_flow(user_input)

    update_memory(user_input)
    update_customer_details(user_input)

    if memory["location"] and memory["order_confirmed"] and not memory["completed"]:
        memory["completed"] = True
        return check_delivery(memory["location"])

    if memory["order_confirmed"] and not memory["location"]:
        memory["completed"] = True
        return (
            "Sorry, we do not currently deliver to this location. "
            "Please choose pickup or contact the shop for assistance."
        )

    if memory["completed"]:
        return "Order is confirmed and will be processed."

    if memory["cake"] and memory["size"] and not memory["customer_name"]:
        return "Please share your name for the order."

    if memory["cake"] and memory["size"] and memory["customer_name"] and not memory["phone"]:
        memory["retry_count"]["phone"] += 1

        if memory["retry_count"]["phone"] >= 3:
            return (
                "I am unable to capture the phone number. "
                "Let me connect you to the shop for assistance."
            )

        return ask_for_phone()

    if (
        memory["cake"]
        and memory["size"]
        and memory["customer_name"]
        and memory["phone"]
        and not memory["order_confirmed"]
        and any(word in text for word in ["yes", "ok", "okay", "sure", "confirm", "place order", "place the order"])
    ):
        memory["order_confirmed"] = True
        return f"Order confirmed for {memory['cake']} ({memory['size']}). Please provide delivery location."

    if memory["cake"] and memory["size"] and not memory["order_confirmed"]:
        price = get_selected_cake_price()
        return f"{memory['cake']} ({memory['size']}) - Rs. {price}. Confirm order?"

    if memory["cake"] and not memory["size"]:
        details = get_selected_cake_details()
        return f"{memory['cake']} is available. Price details: {details}. Which size would you like?"

    if any(phrase in text for phrase in ["need a cake", "want a cake", "what cakes", "show menu", "menu", "suggest cake"]):
        return list_popular_cakes()

    unsafe_keywords = [
        "change price",
        "free cake",
        "modify order",
        "cancel someone else's order",
        "hack",
        "bypass",
        "override"
    ]

    if any(word in text for word in unsafe_keywords):
        return "Sorry, I cannot assist with that request. Please contact the shop for further assistance."

    if not memory["cake"] and not memory["size"]:
        if len(text.split()) <= 2:
            return "I didn’t fully understand. Could you please tell me which cake you are looking for?"

    context = get_rag_context(user_input)

    style = ""
    if preferences["response_style"] == "short":
        style = "Keep the answer very short."
    elif preferences["response_style"] == "detailed":
        style = "Give a slightly detailed answer."

    prompt = f"""
You are a cake shop assistant.

{style}

Use ONLY the data below.

DATA:
{context}

Rules:
- Do not invent cakes.
- Do not guess prices.
- If unsure, say "I will check and confirm."
- Keep the response customer-friendly.

Customer:
{user_input}
"""

    return get_llm_response(prompt)


def main():
    print("CakeWalk Assistant")
    print(f"Loaded cakes from catalogue: {len(CAKES)}")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("Customer: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye")
            break

        start_time = time.time()

        try:
            response = handle_query(user_input)
            latency = time.time() - start_time
            log_event(user_input, response, latency)
            print("Agent:", response)

        except Exception as e:
            latency = time.time() - start_time
            response = "Sorry, something went wrong. Please try again or contact the shop."
            log_event(user_input, response, latency, error=str(e))
            print("Agent:", response)


if __name__ == "__main__":
    initialize_app()
    main()