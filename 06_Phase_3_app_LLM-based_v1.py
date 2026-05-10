# Phase 3: LLM-Based Agent

from llm_client import get_llm_response


def get_llm_based_response(user_input: str) -> str:
    prompt = f"""
You are a friendly cake shop assistant replying on WhatsApp.

Rules:
- Keep responses short and friendly
- Do not make up prices
- If unsure, say you will check and confirm
- Sound natural and conversational

Customer message:
{user_input}
"""

    response = get_llm_response(prompt)
    return response


def main():
    print("CakeWalk Assistant (LLM Version)")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("Customer: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        response = get_llm_based_response(user_input)

        print("Agent:", response)


if __name__ == "__main__":
    main()