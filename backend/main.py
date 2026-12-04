
from datetime import date
from typing import Optional
import traceback

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.graph.trip_graph import trip_graph


# ==========================================
# TripPilotAI - Main Backend Application
# ==========================================

app = FastAPI(
    title="TripPilotAI",
    description="AI-powered Multi-Agent Travel Planning Platform",
    version="2.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# ==========================================
# CORS Configuration
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Trip Request Model
# ==========================================

class TripRequest(BaseModel):

    destination: str = Field(..., min_length=2)
    origin: Optional[str] = None

    start_date: Optional[str] = None
    end_date: Optional[str] = None

    days: Optional[int] = Field(default=None, ge=1)

    budget: float = Field(..., gt=0)
    travelers: int = Field(default=1, ge=1)

    preferences: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)

    transport_preferences: list[str] = Field(
        default_factory=list
    )


# ==========================================
# Logging Utility
# ==========================================

def log_agent(name: str, status: str, message: str = ""):

    print("\n" + "=" * 55, flush=True)
    print(f"  {name.upper()} AGENT - {status.upper()}", flush=True)

    if message:
        print(f"  {message}", flush=True)

    print("=" * 55, flush=True)


# ==========================================
# Root API
# ==========================================

@app.get("/")
async def root():

    return {
        "application": "TripPilotAI",
        "message": "Welcome to TripPilotAI Backend",
        "status": "running",
        "version": "2.1.0",
        "documentation": "/docs"
    }


# ==========================================
# Health Check API
# ==========================================

@app.get("/api/health")
async def health_check():

    return {
        "status": "healthy",
        "application": "TripPilotAI",
        "backend": "FastAPI",
        "ai_agents": "connected",
        "workflow": "LangGraph"
    }


# ==========================================
# Date Validation
# ==========================================

def calculate_trip_days(request: TripRequest) -> int:

    days = request.days

    if bool(request.start_date) != bool(request.end_date):
        raise HTTPException(
            status_code=400,
            detail="Please provide both start_date and end_date."
        )

    if request.start_date and request.end_date:

        try:
            start = date.fromisoformat(request.start_date)
            end = date.fromisoformat(request.end_date)

        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Dates must use YYYY-MM-DD format."
            )

        if end < start:
            raise HTTPException(
                status_code=400,
                detail="End date cannot be before start date."
            )

        calculated_days = (end - start).days + 1

        if days is not None and days != calculated_days:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Duration mismatch. You entered {days} days, "
                    f"but the dates represent {calculated_days} days."
                )
            )

        days = calculated_days

    if days is None:
        raise HTTPException(
            status_code=400,
            detail="Provide trip duration using days or both dates."
        )

    return days


# ==========================================
# Trip Planning API
# ==========================================

@app.post("/api/trips/plan")
def plan_trip(request: TripRequest):

    # 1. Validate input
    origin = (request.origin or "").strip()
    destination = request.destination.strip()

    if len(destination) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid destination."
        )

    if origin and len(origin) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid origin."
        )

    if request.budget == float("inf") or request.budget != request.budget:
        raise HTTPException(
            status_code=400,
            detail="Budget must be a valid finite number."
        )

    # 2. Calculate trip duration
    days = calculate_trip_days(request)

    # 3. Select interests
    selected_interests = (
        request.interests or request.preferences
    )

    # 4. Prepare LangGraph input
    trip_input = {
        "origin": origin or "Not specified",
        "destination": destination,
        "start_date": request.start_date or "",
        "end_date": request.end_date or "",
        "days": days,
        "budget": request.budget,
        "travelers": request.travelers,
        "interests": selected_interests,
        "transport_preferences": request.transport_preferences
    }

    # 5. Execute multi-agent workflow
    try:

        print("\n\n", flush=True)
        print("#" * 65, flush=True)
        print("          TRIPPILOTAI - MULTI-AGENT EXECUTION", flush=True)
        print("#" * 65, flush=True)

        print(f"Origin       : {trip_input['origin']}", flush=True)
        print(f"Destination  : {trip_input['destination']}", flush=True)
        print(f"Budget       : Rs. {trip_input['budget']}", flush=True)
        print(f"Duration     : {days} days", flush=True)
        print(f"Travelers    : {trip_input['travelers']}", flush=True)
        print(f"Interests    : {selected_interests}", flush=True)
        print(
            f"Transport    : {request.transport_preferences}",
            flush=True
        )

        log_agent(
            "Coordinator",
            "Executing",
            "Initializing the trip planning workflow."
        )

        # Run all agents through LangGraph
        result = trip_graph.invoke(trip_input)

        # 6. Collect agent statuses
        agent_status = {
            "coordinator": result.get("workflow_status"),
            "research": result.get("research_status"),
            "destination": result.get("destination_status"),
            "budget": result.get("budget_status"),
            "transport": result.get("transport_status"),
            "itinerary": result.get("itinerary_status")
        }

        # 7. Print execution summary
        print("\n\n", flush=True)
        print("#" * 65, flush=True)
        print("          AGENT EXECUTION SUMMARY", flush=True)
        print("#" * 65, flush=True)

        for agent, status in agent_status.items():

            log_agent(
                agent,
                str(status or "unknown"),
                "Execution status received from LangGraph."
            )

        # 8. Check coordinator
        if result.get("workflow_status") != "initialized":

            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Trip request validation failed.",
                    "error": result.get("error", "Invalid trip input."),
                    "agent_status": agent_status
                }
            )

        # 9. Check all required agents
        required_agents = [
            "research",
            "destination",
            "budget",
            "transport",
            "itinerary"
        ]

        failed_agents = []

        for agent in required_agents:

            status_key = f"{agent}_status"

            if result.get(status_key) != "completed":

                error_key = f"{agent}_error"

                failed_agents.append({
                    "agent": agent,
                    "status": result.get(status_key, "unknown"),
                    "error": result.get(error_key, "Agent execution failed.")
                })

        if failed_agents:

            raise HTTPException(
                status_code=502,
                detail={
                    "message": "One or more AI agents failed.",
                    "failed_agents": failed_agents,
                    "agent_status": agent_status
                }
            )

        # 10. Collect budget results
        budget_data = {
            "daily_budget": result.get("daily_budget"),
            "per_person_budget": result.get("per_person_budget"),
            "daily_per_person_budget": result.get(
                "daily_per_person_budget"
            ),
            "allocation": result.get("budget_allocation"),
            "recommendations": result.get("budget_recommendations"),
            "warning": result.get("budget_warning")
        }

        # 11. Build final API response
        final_response = {
            "success": True,

            "message": "Trip itinerary generated successfully!",

            "trip_details": {
                "origin": trip_input["origin"],
                "destination": trip_input["destination"],
                "start_date": trip_input["start_date"],
                "end_date": trip_input["end_date"],
                "days": days,
                "budget": request.budget,
                "travelers": request.travelers,
                "interests": selected_interests,
                "transport_preferences": request.transport_preferences
            },

            "agent_status": agent_status,

            "budget": budget_data,

            "transport": result.get("transport_plan"),

            "research": result.get("research_findings"),

            "destination_analysis": result.get(
                "destination_analysis"
            ),

            "itinerary": result.get("itinerary")
        }

        # 12. Final execution message
        print("\n" + "#" * 65, flush=True)
        print("       TRIP PLAN GENERATED SUCCESSFULLY", flush=True)
        print("#" * 65, flush=True)

        return final_response

    except HTTPException:
        raise

    except Exception as error:

        print("\nTRIPPILOTAI EXECUTION ERROR", flush=True)
        print(str(error), flush=True)

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An error occurred while generating the trip plan.",
                "error": str(error)
            }
        )


# ==========================================
# Application Startup
# ==========================================

@app.on_event("startup")
async def startup_event():

    print("\n" + "#" * 55, flush=True)
    print("             TRIPPILOTAI BACKEND", flush=True)
    print("#" * 55, flush=True)

    print("FastAPI server started successfully", flush=True)
    print("LangGraph workflow connected", flush=True)
    print("API Documentation: /docs", flush=True)
    print("Health Check: /api/health", flush=True)
    print("Trip Planning: /api/trips/plan", flush=True)

    print("#" * 55, flush=True)
