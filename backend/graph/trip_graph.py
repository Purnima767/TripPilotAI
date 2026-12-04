
from langgraph.graph import StateGraph, END

from backend.agents.coordinator import coordinator
from backend.agents.research_agent import research_agent
from backend.agents.destination import destination_agent
from backend.agents.budget import budget_agent
from backend.agents.transport import transport_agent
from backend.agents.itinerary import itinerary_agent


def build_trip_graph():

    workflow = StateGraph(dict)

    # Register agents
    workflow.add_node("coordinator", coordinator)
    workflow.add_node("research", research_agent)
    workflow.add_node("destination", destination_agent)
    workflow.add_node("budget", budget_agent)
    workflow.add_node("transport", transport_agent)
    workflow.add_node("itinerary", itinerary_agent)

    # Execution flow
    workflow.set_entry_point("coordinator")

    workflow.add_edge("coordinator", "research")
    workflow.add_edge("research", "destination")
    workflow.add_edge("destination", "budget")
    workflow.add_edge("budget", "transport")
    workflow.add_edge("transport", "itinerary")
    workflow.add_edge("itinerary", END)

    return workflow.compile()


trip_graph = build_trip_graph()
