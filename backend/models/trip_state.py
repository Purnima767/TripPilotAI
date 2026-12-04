
from typing import TypedDict, Optional, Any

class TripState(TypedDict, total=False):

    # Trip details
    origin: str
    destination: str
    start_date: str
    end_date: str
    days: int
    budget: float
    travelers: int
    interests: list
    preferences: dict

    # Coordinator
    workflow_status: str

    # Research Agent
    research_findings: str
    research_status: str
    research_error: str

    # Destination Agent
    destination_analysis: dict
    destination_status: str
    destination_error: str

    # Budget Agent
    daily_budget: float
    per_person_budget: float
    daily_per_person_budget: float
    budget_allocation: dict
    budget_recommendations: str
    budget_status: str
    budget_error: str

    # Transport Agent
    transport_preferences: list
    transport_plan: dict
    transport_status: str
    transport_error: str

    # Itinerary Agent
    itinerary: dict
    itinerary_status: str
    itinerary_error: str