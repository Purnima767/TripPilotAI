
def coordinator(state: dict) -> dict:
    """
    TripPilotAI Coordinator Agent.
    Validates and initializes dynamic trip requests.
    """

    print("\n========== COORDINATOR STARTED ==========")

    try:
        origin = str(state.get("origin") or "").strip()
        destination = str(state.get("destination") or "").strip()
        budget = state.get("budget")
        days = state.get("days", 1)
        travelers = state.get("travelers", 1)

        interests = state.get("interests") or []
        transport_preferences = (
            state.get("transport_preferences") or []
        )

        # Validate destination
        if len(destination) < 2:
            raise ValueError("Please provide a valid destination.")

        # Validate origin
        if origin and len(origin) < 2:
            raise ValueError("Please provide a valid starting location.")

        # Validate duration
        if isinstance(days, bool) or not isinstance(days, int) or days <= 0:
            raise ValueError("Trip duration must be a positive whole number.")

        # Validate travelers
        if (
            isinstance(travelers, bool)
            or not isinstance(travelers, int)
            or travelers <= 0
        ):
            raise ValueError("Number of travelers must be positive.")

        # Validate budget
        if (
            isinstance(budget, bool)
            or not isinstance(budget, (int, float))
            or budget <= 0
        ):
            raise ValueError("Budget must be greater than zero.")

        # Validate interests
        if not isinstance(interests, list):
            raise ValueError("Interests must be provided as a list.")

        if not isinstance(transport_preferences, list):
            raise ValueError("Transport preferences must be a list.")

        # Clean user inputs
        state["origin"] = origin or "Not specified"
        state["destination"] = destination
        state["budget"] = float(budget)
        state["days"] = days
        state["travelers"] = travelers

        state["interests"] = [
            str(item).strip()
            for item in interests
            if str(item).strip()
        ]

        state["transport_preferences"] = [
            str(item).strip().lower()
            for item in transport_preferences
            if str(item).strip()
        ]

        state["workflow_status"] = "initialized"
        state.pop("error", None)

        print(f"Origin: {state['origin']}")
        print(f"Destination: {destination}")
        print(f"Budget: ₹{budget}")
        print(f"Duration: {days} days")
        print(f"Travelers: {travelers}")
        print(f"Interests: {state['interests']}")
        print(f"Transport: {state['transport_preferences']}")

        print("Coordinator initialized successfully!")

    except (ValueError, TypeError) as error:
        state["workflow_status"] = "failed"
        state["error"] = str(error)
        print(f"Coordinator validation failed: {error}")

    return state
