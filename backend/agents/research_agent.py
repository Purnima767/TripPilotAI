
from backend.services.llm_service import invoke_with_fallback


# ==========================================
# TripPilotAI - Research Agent
# ==========================================

def research_agent(state: dict) -> dict:

    print("\n========== RESEARCH AGENT STARTED ==========")

    destination = str(state.get("destination") or "").strip()
    origin = str(state.get("origin") or "Not specified").strip()

    days = state.get("days", 1)
    budget = state.get("budget", 0)
    travelers = state.get("travelers", 1)

    interests = state.get("interests") or []
    transport_preferences = state.get("transport_preferences") or []

    if not destination:
        state["research_error"] = "Destination is required."
        state["research_status"] = "failed"
        return state

    try:
        prompt = f"""
You are TripPilotAI's professional travel research agent.

Prepare personalized travel research using these actual trip details.

TRIP DETAILS
Starting Location: {origin}
Destination: {destination}
Duration: {days} days
Total Budget: ₹{budget}
Travelers: {travelers}
Interests: {interests}
Preferred Transport: {transport_preferences}

YOUR TASKS

1. Destination overview and major attractions.
2. Tourist attractions matching the user's interests.
3. Famous local foods and affordable food options.
4. Activities and experiences.
5. Practical travel considerations from the origin.
6. Budget-friendly recommendations.
7. Weather, packing, safety and local transport tips.

IMPORTANT RULES

- Always use the destination entered by the user.
- Never assume a fixed destination.
- Personalize recommendations using the provided interests.
- Consider the actual trip duration and budget.
- Do not invent live prices, opening hours, schedules or availability.
- Mark approximate information clearly.
- Mention details that require verification.
- Use simple headings and practical recommendations.

Generate a useful, detailed travel research report.
"""

        print(f"Researching: {origin} to {destination}")
        print("Using automatic Groq/Gemini fallback...")

        response = invoke_with_fallback(
            prompt,
            max_tokens=1800
        )

        research_result = getattr(response, "content", None)

        if not research_result or not str(research_result).strip():
            raise ValueError("Research Agent received an empty LLM response.")

        state["research_findings"] = str(research_result).strip()
        state["research_status"] = "completed"

        state.pop("research_error", None)

        print("\nResearch Agent completed successfully!")

    except Exception as error:

        state["research_error"] = str(error)
        state["research_status"] = "failed"

        print("\n========== RESEARCH AGENT ERROR ==========")
        print(str(error))

    return state
