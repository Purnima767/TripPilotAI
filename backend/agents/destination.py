
from backend.services.llm_service import invoke_with_fallback


# ==========================================
# TripPilotAI - Destination Analysis Agent
# ==========================================

def destination_agent(state: dict) -> dict:

    print("\n========== DESTINATION AGENT STARTED ==========")

    destination = str(state.get("destination") or "").strip()
    origin = str(state.get("origin") or "Not specified").strip()

    budget = state.get("budget", 0)
    days = state.get("days", 1)
    travelers = state.get("travelers", 1)

    interests = state.get("interests") or []
    transport_preferences = state.get("transport_preferences") or []

    research = state.get("research_findings", "")

    if not destination:
        state["destination_error"] = "Destination is required."
        state["destination_status"] = "failed"
        return state

    try:
        prompt = f"""
You are TripPilotAI's expert destination analysis agent.

Analyze the destination based on the user's actual trip requirements.

TRIP DETAILS
Starting Location: {origin}
Destination: {destination}
Total Budget: ₹{budget}
Trip Duration: {days} days
Travelers: {travelers}
Interests: {interests}
Preferred Transport: {transport_preferences}

PREVIOUS RESEARCH
{research}

YOUR TASKS

1. DESTINATION OVERVIEW
Explain the destination and its main attractions.

2. ATTRACTIONS
Recommend places matching the user's interests.
Explain why each place is worth visiting.

3. FOOD AND CULTURE
Suggest local foods and cultural experiences.

4. AREAS TO EXPLORE
Group nearby attractions where practical.
Avoid unnecessary travel between distant places.

5. BUDGET SUITABILITY
Consider the total budget and number of travelers.
Identify possible budget limitations.
Do not assume unverified prices.

6. DURATION
Prioritize must-visit places within {days} days.

7. TRANSPORT
Consider travel from {origin} and preferred transport.
Do not invent live schedules or availability.

8. PLANNING TIPS
Mention preparation, seasonal considerations,
safety and accessibility.

IMPORTANT RULES
- Analyze the exact destination entered by the user.
- Never assume a fixed destination.
- Personalize using the selected interests.
- Respect the trip duration and budget.
- Do not invent current prices, opening hours,
  weather conditions or availability.
- Clearly label approximate information.
- Avoid repeating the entire previous research report.
- Provide practical explanations with clear headings.

Generate a detailed destination analysis.
"""

        print(f"Analyzing destination: {destination}")
        print("Using automatic Groq/Gemini fallback...")

        response = invoke_with_fallback(
            prompt,
            max_tokens=1800
        )

        analysis = getattr(response, "content", None)

        if not analysis or not str(analysis).strip():
            raise ValueError(
                "Destination Agent received an empty AI response."
            )

        state["destination_analysis"] = {
            "destination": destination,
            "analysis": str(analysis).strip(),
            "status": "completed"
        }

        state["destination_status"] = "completed"

        state.pop("destination_error", None)

        print("\nDestination Agent completed successfully!")

    except Exception as error:

        state["destination_error"] = str(error)
        state["destination_status"] = "failed"

        print("\n========== DESTINATION AGENT ERROR ==========")
        print(str(error))

    return state
