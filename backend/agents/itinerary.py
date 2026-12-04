
from backend.services.llm_service import invoke_with_fallback


# ==========================================
# TripPilotAI - Itinerary Planning Agent
# ==========================================

def itinerary_agent(state: dict) -> dict:

    print("\n========== ITINERARY AGENT STARTED ==========")

    try:
        # 1. Read trip details
        origin = str(state.get("origin") or "Not specified").strip()
        destination = str(state.get("destination") or "").strip()

        days = state.get("days", 1)
        travelers = state.get("travelers", 1)
        budget = state.get("budget", 0)

        interests = state.get("interests") or []

        # 2. Validate destination
        if len(destination) < 2:
            raise ValueError("A valid destination is required.")

        # 3. Validate duration
        if (
            isinstance(days, bool)
            or not isinstance(days, int)
            or days <= 0
        ):
            raise ValueError("Invalid trip duration.")

        # 4. Validate travelers
        if (
            isinstance(travelers, bool)
            or not isinstance(travelers, int)
            or travelers <= 0
        ):
            raise ValueError("Invalid number of travelers.")

        # 5. Validate budget
        if (
            isinstance(budget, bool)
            or not isinstance(budget, (int, float))
            or budget <= 0
        ):
            raise ValueError("Invalid travel budget.")

        # 6. Normalize interests
        if not isinstance(interests, list):
            raise ValueError("Interests must be a list.")

        interests = [
            str(item).strip()
            for item in interests
            if str(item).strip()
        ]

        # 7. Calculate trip budget details
        daily_budget = budget / days
        daily_per_person = budget / (days * travelers)

        nights = state.get("nights", max(days - 1, 0))

        if (
            isinstance(nights, bool)
            or not isinstance(nights, int)
            or nights < 0
        ):
            raise ValueError("Invalid accommodation nights.")

        # 8. Validate budget allocation
        budget_allocation = state.get("budget_allocation")

        if not isinstance(budget_allocation, dict):
            raise ValueError(
                "Budget allocation from Budget Agent is missing."
            )

        required_categories = [
            "transport",
            "accommodation",
            "food",
            "local_transport",
            "activities",
            "emergency"
        ]

        for category in required_categories:

            value = budget_allocation.get(category)

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or value < 0
            ):
                raise ValueError(
                    f"Invalid budget allocation: {category}"
                )

        allocation_total = sum(
            budget_allocation[category]
            for category in required_categories
        )

        allocation_valid = (
            round(allocation_total, 2) == round(budget, 2)
        )

        state["budget_allocation_valid"] = allocation_valid

        if not allocation_valid:
            raise ValueError(
                f"Budget allocation mismatch. "
                f"Allocated: ₹{allocation_total:.2f}, "
                f"Total budget: ₹{budget:.2f}"
            )

        # 9. Collect previous agent results
        budget_recommendations = str(
            state.get("budget_recommendations") or ""
        )[:1500]

        research = str(
            state.get("research_findings") or ""
        )[:2000]

        destination_analysis = state.get(
            "destination_analysis", {}
        )

        destination_info = ""

        if isinstance(destination_analysis, dict):
            destination_info = str(
                destination_analysis.get("analysis") or ""
            )[:1500]

        # 10. Collect transport information
        transport_plan = state.get("transport_plan", {})

        transport_recommendations = ""
        transport_budget = budget_allocation["transport"]

        if isinstance(transport_plan, dict):

            transport_recommendations = str(
                transport_plan.get("recommendations") or ""
            )[:2000]

            transport_budget = transport_plan.get(
                "transport_budget",
                transport_budget
            )

        if (
            isinstance(transport_budget, bool)
            or not isinstance(transport_budget, (int, float))
            or transport_budget < 0
            or round(transport_budget, 2)
            != round(budget_allocation["transport"], 2)
        ):
            raise ValueError(
                "Transport budget does not match the Budget Agent allocation."
            )

        # 11. Collect dates
        start_date = state.get("start_date", "Not specified")
        end_date = state.get("end_date", "Not specified")

        # 12. Prepare dynamic itinerary prompt
        prompt = f"""
You are TripPilotAI's professional AI travel itinerary planner.

Create a realistic, personalized day-by-day travel itinerary.

================ TRIP DETAILS ================

Origin: {origin}
Destination: {destination}

Start Date: {start_date}
End Date: {end_date}

Duration: {days} days
Accommodation Nights: {nights}
Number of Travelers: {travelers}

Total Group Budget: INR {budget:.2f}

Daily Group Budget: INR {daily_budget:.2f}

Daily Per Person Budget: INR {daily_per_person:.2f}

User Interests: {interests}

================ BUDGET ALLOCATION ================

{budget_allocation}

Total Allocation: INR {allocation_total:.2f}

Transport: INR {budget_allocation["transport"]}
Accommodation: INR {budget_allocation["accommodation"]}
Food: INR {budget_allocation["food"]}
Local Transport: INR {budget_allocation["local_transport"]}
Activities: INR {budget_allocation["activities"]}
Emergency: INR {budget_allocation["emergency"]}

================ TRANSPORT INFORMATION ================

{transport_recommendations}

Transport Budget: INR {transport_budget}

================ BUDGET RECOMMENDATIONS ================

{budget_recommendations}

================ DESTINATION RESEARCH ================

{research}

================ DESTINATION ANALYSIS ================

{destination_info}

================ YOUR TASK ================

1. Create exactly {days} numbered days.
2. Personalize activities using the user's interests.
3. Consider the origin and destination.
4. Consider travel time between locations.
5. Avoid unrealistic travel schedules.
6. Suggest attractions and nearby places.
7. Include suitable food and local experiences.
8. Consider the number of travelers.
9. Include practical accommodation suggestions.
10. Keep the plan within the supplied budget allocations.

================ DAILY ITINERARY FORMAT ================

For each day provide:

- Day number and theme.
- Morning activities.
- Afternoon activities.
- Evening activities.
- Suggested attractions.
- Food recommendations.
- Local transportation suggestions.
- Estimated group expenses.

================ STRICT BUDGET RULES ================

1. Total spending must not exceed INR {budget:.2f}.
2. All category allocations are group expenses.
3. Transport must stay within INR {transport_budget}.
4. Accommodation must stay within its allocation.
5. Food must stay within its allocation.
6. Local transport must stay within its allocation.
7. Activities must stay within their allocation.
8. Keep emergency reserve separate.
9. Do not count the same expense twice.
10. Clearly distinguish group and per-person costs.
11. Never invent exact ticket prices.
12. Label prices as approximate estimates.
13. Do not claim live booking availability.
14. Accommodation must cover exactly {nights} nights.
15. Do not invent travel schedules or journey durations.
16. Account for long-distance travel time.
17. If an allocation is insufficient, explain the limitation.
18. Do not use emergency money to hide budget shortfalls.

================ FINAL BUDGET SUMMARY ================

Show:

- Transport expenses.
- Accommodation expenses.
- Food expenses.
- Local transportation expenses.
- Activities expenses.
- Emergency reserve.
- Total estimated spending.
- Remaining budget.

Make sure the estimates are consistent with the
provided category allocations.

================ FINAL SECTION ================

Provide:
- Important travel tips.
- Safety suggestions.
- Things to carry.
- Booking verification reminders.

If current prices or schedules are unavailable,
clearly tell the user to verify them before booking.

Use clear headings, tables where useful, and practical language.
"""

        # 13. Generate itinerary
        print("\nGenerating personalized itinerary...")

        response = invoke_with_fallback(
            prompt,
            max_tokens=2500
        )

        itinerary_text = getattr(response, "content", None)

        if (
            not itinerary_text
            or not str(itinerary_text).strip()
        ):
            raise ValueError(
                "AI returned an empty itinerary."
            )

        itinerary_text = str(itinerary_text).strip()

        # 14. Store final itinerary
        state["itinerary"] = {
            "origin": origin,
            "destination": destination,
            "start_date": start_date,
            "end_date": end_date,
            "duration_days": days,
            "nights": nights,
            "travelers": travelers,
            "total_budget": float(budget),
            "daily_budget": round(daily_budget, 2),
            "daily_per_person_budget": round(
                daily_per_person, 2
            ),
            "budget_allocation": budget_allocation,
            "budget_allocation_valid": allocation_valid,
            "transport_budget": float(transport_budget),
            "transport_recommendations": transport_recommendations,
            "plan": itinerary_text,
            "status": "completed"
        }

        state["itinerary_status"] = "completed"

        state.pop("itinerary_error", None)

        # 15. Execution summary
        print("\n========== ITINERARY SUMMARY ==========")

        print(f"Route: {origin} -> {destination}")
        print(f"Duration: {days} days")
        print(f"Travelers: {travelers}")
        print(f"Total Budget: ₹{budget:.2f}")
        print(f"Daily Budget: ₹{daily_budget:.2f}")
        print(f"Accommodation Nights: {nights}")
        print(f"Budget Allocation: ₹{allocation_total:.2f}")
        print(f"Transport Budget: ₹{transport_budget:.2f}")

        print("\nItinerary generated successfully!")
        print("Budget validation passed!")
        print("Transport integration completed!")
        print("ITINERARY AGENT COMPLETED SUCCESSFULLY!")

    except Exception as error:

        state["itinerary_error"] = str(error)
        state["itinerary_status"] = "failed"

        print("\nITINERARY AGENT FAILED!")
        print("Error:", str(error))

    return state
