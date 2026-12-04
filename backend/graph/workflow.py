from typing import TypedDict, List
from langgraph.graph import StateGraph, END

from backend.agents.destination import destination_agent
from backend.agents.budget import budget_agent
from backend.agents.transport import transport_agent
from backend.agents.itinerary import itinerary_agent


class TravelState(TypedDict, total=False):
    origin: str
    destination: str
    budget: float
    days: int
    interests: List[str]
    daily_budget: float


def create_travel_graph():

    graph = StateGraph(TravelState)

    graph.add_node("destination", destination_agent)
    graph.add_node("budget", budget_agent)
    graph.add_node("transport", transport_agent)
    graph.add_node("itinerary", itinerary_agent)

    graph.set_entry_point("destination")

    graph.add_edge("destination", "budget")
    graph.add_edge("budget", "transport")
    graph.add_edge("transport", "itinerary")
    graph.add_edge("itinerary", END)

    return graph.compile()