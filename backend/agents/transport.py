
from backend.services.llm_service import invoke_with_fallback


# ==========================================
# TripPilotAI - Transport Planning Agent
# ==========================================

def transport_agent(state: dict) -> dict:
    """
    Transport Agent:
    Generates personalized transportation recommendations
    based on origin, destination, budget and user preferences.
    """

    print("\n========== TRANSPORT AGENT STARTED ==========")

    try:
        # 1. Read trip details
        origin = str(state.get("origin") or "Not specified").strip()
        destination = str(state.get("destination") or "").strip()

        budget = state.get("budget")
        travelers = state.get("travelers", 1)
        days = state.get("days", 1)

        preferences = state.get("transport_preferences") or []

        # 2. Validate destination
        if not destination:
            raise ValueError("Destination is required.")

        # 3. Validate budget
        if (
            isinstance(budget, bool)
            or not isinstance(budget, (int, float))
            or budget <= 0
        ):
            raise ValueError("Invalid travel budget.")

        # 4. Validate travelers
        if (
            isinstance(travelers, bool)
            or not isinstance(travelers, int)
            or travelers <= 0
        ):
            raise ValueError("Invalid number of travelers.")

        # 5. Validate duration
        if (
            isinstance(days, bool)
            or not isinstance(days, int)
            or days <= 0
        ):
            raise ValueError("Invalid trip duration.")

        # 6. Normalize transport preferences
        if not isinstance(preferences, list):
            raise ValueError("Transport preferences must be a list.")

        preferences = [
            str(item).strip().lower()
            for item in preferences
            if str(item).strip()
        ]

        state["transport_preferences"] = preferences

        # 7. Read budget allocation
        allocation = state.get("budget_allocation")

        if not isinstance(allocation, dict):
            raise ValueError(
                "Budget allocation is unavailable. "
                "Please check the Budget Agent."
            )

        transport_budget = allocation.get("transport")

        if (
            isinstance(transport_budget, bool)
            or not isinstance(transport_budget, (int, float))
            or transport_budget <= 0
        ):
            raise ValueError("Invalid transport budget allocation.")

        # 8. Calculate individual budgets
        per_person_budget = budget / travelers

        transport_per_person = transport_budget / travelers

        daily_transport_budget = transport_budget / days

        # 9. Print execution information
        print(f"Origin: {origin}")
        print(f"Destination: {destination}")
        print(f"Total Budget: ₹{budget:.2f}")
        print(f"Transport Allocation: ₹{transport_budget:.2f}")
        print(f"Travelers: {travelers}")
        print(f"Preferences: {preferences}")

        # 10. Prepare dynamic AI prompt
        prompt = f"""
You are TripPilotAI's professional transportation planning agent.

Create practical transport recommendations using the actual
trip details supplied by the user.

================ TRIP DETAILS ================

Origin: {origin}
Destination: {destination}
Duration: {days} days
Total Trip Budget: INR {budget:.2f}
Number of Travelers: {travelers}

Total Budget Per Person: INR {per_person_budget:.2f}

================ TRANSPORT BUDGET ================

Total Group Transport Allocation:
INR {transport_budget:.2f}

Transport Budget Per Person:
INR {transport_per_person:.2f}

Daily Transport Budget:
INR {daily_transport_budget:.2f}

User Preferred Transport:
{preferences if preferences else "No preference specified"}

================ YOUR TASKS ================

1. ROUTE ANALYSIS
- Analyze travel from {origin} to {destination}.
- Explain practical transportation possibilities.
- Consider the number of travelers.

2. TRANSPORT COMPARISON

Compare suitable options from:

- Train
- Bus
- Flight
- Private car or road travel

Only discuss options that are reasonably applicable.
Do not assume every option is available.

3. USER PREFERENCES
- Give priority to the user's selected transport preferences.
- If multiple preferences are selected, compare them.
- If no preference is selected, recommend suitable options.

4. BUDGET ANALYSIS
- Respect the total transport allocation of
  INR {transport_budget:.2f}.
- Distinguish group expenses from per-person expenses.
- Explain whether an option may exceed the budget.
- Suggest affordable alternatives.

5. FINAL RECOMMENDATION
- Recommend the most practical transport option.
- Explain why it suits the route and budget.
- Consider convenience, travel time and affordability.

6. BOOKING TIPS
- Explain what users should verify before booking.
- Mention ticket availability and current fares must be checked.
- Include practical travel safety suggestions.

================ STRICT RULES ================

1. Never assume a fixed origin or destination.
2. Always use the exact user-provided locations.
3. Respect the user's preferred transport.
4. Do not exceed the transport allocation in recommendations.
5. Clearly label potentially over-budget options.
6. Never invent exact ticket prices.
7. Never invent live schedules or availability.
8. Clearly label approximate estimates.
9. Consider all {travelers} travelers.
10. Recommend realistic alternatives where necessary.

================ OUTPUT FORMAT ================

A. Route Analysis
B. Transport Comparison
C. Budget Considerations
D. Preferred Transport Analysis
E. Final Recommendation
F. Booking and Safety Tips

Generate a personalized transport report.
"""

        # 11. Generate recommendations
        print("\nGenerating AI transport recommendations...")

        response = invoke_with_fallback(
            prompt,
            max_tokens=1500
        )

        recommendations = getattr(response, "content", None)

        if (
            not recommendations
            or not str(recommendations).strip()
        ):
            raise ValueError(
                "AI returned an empty transport recommendation."
            )

        # 12. Save transport results
        state["transport_plan"] = {
            "origin": origin,
            "destination": destination,
            "duration": days,
            "travelers": travelers,
            "total_trip_budget": float(budget),
            "transport_budget": float(transport_budget),
            "transport_per_person_budget": round(
                transport_per_person, 2
            ),
            "preferences": preferences,
            "recommendations": str(recommendations).strip(),
            "status": "completed"
        }

        state["transport_recommendations"] = str(
            recommendations
        ).strip()

        state["transport_status"] = "completed"

        state.pop("transport_error", None)

        # 13. Execution summary
        print("\n========== TRANSPORT SUMMARY ==========")

        print(f"Route: {origin} -> {destination}")
        print(f"Travelers: {travelers}")
        print(f"Transport Budget: ₹{transport_budget:.2f}")
        print(
            f"Per Person Transport Budget: "
            f"₹{transport_per_person:.2f}"
        )

        print("\nTransport Agent completed successfully!")

    except Exception as error:

        state["transport_error"] = str(error)
        state["transport_status"] = "failed"

        print("\n========== TRANSPORT AGENT ERROR ==========")
        print(str(error))

    return state
