
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

from backend.services.llm_service import invoke_with_fallback


# ==========================================
# TripPilotAI - Budget Planning Agent
# ==========================================

def budget_agent(state: dict) -> dict:
    """
    Budget Agent:
    Calculates dynamic trip budgets and generates
    personalized AI budget recommendations.
    """

    print("\n========== BUDGET AGENT STARTED ==========")

    # 1. Read trip details
    budget_input = state.get("budget")
    days = state.get("days", 1)
    travelers = state.get("travelers", 1)

    destination = state.get("destination", "Not specified")
    origin = state.get("origin", "Not specified")

    interests = state.get("interests", [])
    transport_preferences = state.get(
        "transport_preferences", []
    )

    # 2. Validate inputs
    if (
        isinstance(budget_input, bool)
        or not isinstance(budget_input, (int, float))
    ):
        state["budget_error"] = "Invalid travel budget."
        state["budget_status"] = "failed"
        return state

    if (
        not isinstance(days, int)
        or isinstance(days, bool)
        or days <= 0
    ):
        state["budget_error"] = "Invalid trip duration."
        state["budget_status"] = "failed"
        return state

    if (
        not isinstance(travelers, int)
        or isinstance(travelers, bool)
        or travelers <= 0
    ):
        state["budget_error"] = "Invalid number of travelers."
        state["budget_status"] = "failed"
        return state

    # 3. Normalize budget to currency precision
    try:
        budget_decimal = Decimal(str(budget_input))

        if not budget_decimal.is_finite() or budget_decimal <= 0:
            raise ValueError("Budget must be greater than zero.")

        budget_decimal = budget_decimal.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        if budget_decimal <= 0:
            raise ValueError("Budget must be at least ₹0.01.")

    except (InvalidOperation, ValueError, TypeError):
        state["budget_error"] = "Please enter a valid positive budget."
        state["budget_status"] = "failed"
        return state

    budget = float(budget_decimal)
    state["budget"] = budget

    # 4. Calculate budget summaries
    daily_budget = budget / days
    per_person_budget = budget / travelers

    daily_per_person_budget = budget / (days * travelers)

    nights = max(days - 1, 0)

    state["daily_budget"] = round(daily_budget, 2)
    state["per_person_budget"] = round(per_person_budget, 2)

    state["daily_per_person_budget"] = round(
        daily_per_person_budget, 2
    )

    state["nights"] = nights

    # 5. Calculate category-wise budget allocation
    percentages = {
        "transport": Decimal("25"),
        "accommodation": Decimal("30"),
        "food": Decimal("20"),
        "local_transport": Decimal("10"),
        "activities": Decimal("10"),
        "emergency": Decimal("5")
    }

    allocation = {}

    for category, percentage in percentages.items():

        amount = (
            budget_decimal * percentage / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        allocation[category] = amount

    # 6. Adjust rounding difference
    allocated_total = sum(allocation.values())

    difference = budget_decimal - allocated_total

    allocation["emergency"] += difference

    # Convert Decimal values into regular floats
    allocation = {
        category: float(amount)
        for category, amount in allocation.items()
    }

    state["budget_allocation"] = allocation

    # 7. Prepare AI budget recommendations
    prompt = f"""
You are TripPilotAI's professional travel budget planning agent.

Create a practical budget report using the actual user inputs.

================ TRIP DETAILS ================

Origin: {origin}
Destination: {destination}
Total Group Budget: INR {budget:.2f}
Duration: {days} days
Accommodation Nights: {nights}
Number of Travelers: {travelers}
Interests: {interests}
Preferred Transport: {transport_preferences}

================ BUDGET SUMMARY ================

Total Group Budget: INR {budget:.2f}

Daily Group Budget: INR {daily_budget:.2f}

Total Budget Per Person: INR {per_person_budget:.2f}

Daily Budget Per Person: INR {daily_per_person_budget:.2f}

================ FIXED ALLOCATION ================

{allocation}

================ STRICT RULES ================

1. The total group budget is INR {budget:.2f}.

2. Do not recommend spending above the total budget.

3. Transport allocation:
   INR {allocation['transport']:.2f}

4. Accommodation allocation:
   INR {allocation['accommodation']:.2f}

5. Food allocation:
   INR {allocation['food']:.2f}

6. Local transport allocation:
   INR {allocation['local_transport']:.2f}

7. Activities allocation:
   INR {allocation['activities']:.2f}

8. Emergency allocation:
   INR {allocation['emergency']:.2f}

9. Do not change the category allocations.

10. Clearly distinguish group costs from per-person costs.

11. Consider the number of travelers.

12. Consider the number of accommodation nights.

13. Consider the user's preferred transport.

14. Do not invent current prices, booking availability
    or verified transport fares.

15. Label suggested prices as approximate estimates.

16. If the budget is insufficient for the destination,
    clearly explain the limitations.

17. Never hide a budget shortfall by inventing cheaper prices.

================ GENERATE THESE SECTIONS ================

1. Overall budget analysis.
2. Category-wise spending guidance.
3. Accommodation suggestions.
4. Food and dining recommendations.
5. Transport and local travel expenses.
6. Activities and sightseeing expenses.
7. Money-saving strategies.
8. Emergency fund management.
9. Final budget summary.

Keep the report practical, clear and personalized.
"""

    # 8. Generate AI recommendations
    try:
        print(f"Destination: {destination}")
        print(f"Total Budget: ₹{budget:.2f}")
        print(f"Duration: {days} days")
        print(f"Travelers: {travelers}")

        response = invoke_with_fallback(
            prompt,
            max_tokens=1500
        )

        recommendations = getattr(response, "content", None)

        if not recommendations or not str(recommendations).strip():
            raise ValueError(
                "AI returned an empty budget recommendation."
            )

        state["budget_recommendations"] = str(
            recommendations
        ).strip()

        state.pop("budget_warning", None)

        print("\nAI budget recommendations generated!")

    except Exception as error:

        # Keep calculated budget even if the LLM fails
        state["budget_recommendations"] = (
            "AI recommendations are temporarily unavailable. "
            "The following calculated budget allocation is available: "
            + str(allocation)
        )

        state["budget_warning"] = str(error)

        print(f"Budget AI recommendation warning: {error}")

    # 9. Mark budget calculation completed
    state["budget_status"] = "completed"

    print("\n========== BUDGET SUMMARY ==========")

    print(f"Total Budget: ₹{budget:.2f}")
    print(f"Daily Group Budget: ₹{daily_budget:.2f}")
    print(f"Per Person Budget: ₹{per_person_budget:.2f}")
    print(f"Accommodation Nights: {nights}")

    print("\nBudget Allocation:")

    for category, amount in allocation.items():
        print(f"{category.title()}: ₹{amount:.2f}")

    print(
        f"\nTotal Allocated: ₹{sum(allocation.values()):.2f}"
    )

    print("Budget Agent completed successfully!")

    return state
