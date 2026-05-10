from llm_client import get_llm_response


def get_llm_response_v1(user_input):
    prompt = f"""
You are a friendly cake shop assistant replying on WhatsApp.

Customer message:
{user_input}
"""
    return get_llm_response(prompt)


def get_llm_response_v2(user_input):
    prompt = f"""
You are a professional cake shop assistant.

Rules:
- Be short and clear
- Only mention cakes if sure
- Ask clarification if unsure

Customer message:
{user_input}
"""
    return get_llm_response(prompt)


def get_llm_response_v3(user_input):
    prompt = f"""
You are a cake shop assistant.

Strict rules:
- Do NOT assume cake availability
- Do NOT invent items
- If unsure, say "I will check and confirm"
- Keep WhatsApp tone friendly

Customer message:
{user_input}
"""
    return get_llm_response(prompt)


def main():
    print("CakeWalk Prompt Comparison Mode\n")

    test_questions = [
        "what cakes do you have",
        "do you have mango",
        "do you have eggless cake",
        "delivery to kakkanad"
    ]

    for q in test_questions:
        print("\n==============================")
        print("Customer:", q)

        print("\nV1 Response:")
        print(get_llm_response_v1(q))

        print("\nV2 Response:")
        print(get_llm_response_v2(q))

        print("\nV3 Response:")
        print(get_llm_response_v3(q))


if __name__ == "__main__":
    main()