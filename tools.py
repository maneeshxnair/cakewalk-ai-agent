# Phase 5: Tools

def load_serviceable_locations():
    with open("serviceable_locations.txt", "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]


def check_delivery(location: str) -> str:
    location = location.lower().strip()

    serviceable_areas = load_serviceable_locations()

    for area in serviceable_areas:
        if area in location:
            return f"Yes, we deliver to {area.title()}. Delivery charges depend on distance."

    return "Sorry, delivery is not available in this location. We can arrange pickup."

def check_refund_eligibility(issue: str) -> str:
    issue = issue.lower()

    if "damaged at delivery" in issue:
        return "Eligible for replacement. Please share photo proof."

    elif "spoiled later" in issue:
        return "Not eligible for refund. Please follow storage instructions."

    elif "taste issue" in issue:
        return "Taste preferences are subjective. Escalating to owner."

    else:
        return "I will check and confirm with the owner."