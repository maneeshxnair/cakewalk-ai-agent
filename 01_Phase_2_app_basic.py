# Phase 2: Basic Rule-Based Agent

def get_basic_response(user_input: str) -> str:
    user_input = user_input.lower()

    # Simple rule-based responses
    if "chocolate" in user_input:
        return "We have Chocolate Cake. 1 Kg costs ₹715."

    elif "red velvet" in user_input:
        return "Red Velvet Cake is available. 1 Kg costs ₹775."

    elif "delivery" in user_input:
        return "We provide home delivery. Charges depend on location."

    elif "eggless" in user_input:
        return "Yes, eggless cakes are available."

    else:
        return "Sorry, I didn’t understand. Please contact the shop."


def main():
    print("🍰 Welcome to CakeWalk (Basic Version)")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("Customer: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        response = get_basic_response(user_input)
        print("Agent:", response)


if __name__ == "__main__":
    main()