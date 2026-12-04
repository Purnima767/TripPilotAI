
import ast
import streamlit as st
import requests

# =====================================
# TripPilotAI - Streamlit Frontend
# =====================================

API_URL = "http://127.0.0.1:8000/api/trips/plan"

st.set_page_config(
    page_title="TripPilotAI",
    page_icon="✈️",
    layout="wide"
)


# =====================================
# Helper: Clean AI Response
# =====================================

def clean_ai_text(value):
    """
    Converts AI content blocks into readable text.
    Handles plain strings, lists, dictionaries,
    and Python-style string representations.
    """

    if value is None:
        return ""

    # Parse string representations of Python lists/dicts
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)

            if isinstance(parsed, (list, dict)):
                return clean_ai_text(parsed)

        except (ValueError, SyntaxError):
            pass

        return value

    # Extract text from content blocks
    if isinstance(value, dict):
        if "text" in value:
            return clean_ai_text(value["text"])

        return str(value)

    # Combine multiple text blocks
    if isinstance(value, list):
        parts = [
            clean_ai_text(item)
            for item in value
        ]

        return "\n\n".join(
            part for part in parts if part.strip()
        )

    return str(value)


# =====================================
# Custom Styling
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

.main-title {
    font-size: 42px;
    font-weight: bold;
    color: #123b56;
}

.subtitle {
    font-size: 18px;
    color: #526477;
}

div.stButton > button {
    background-color: #087e8b;
    color: white;
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# Header
# =====================================

st.markdown(
    '<p class="main-title">✈️ TripPilotAI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Your AI-Powered Multi-Agent Travel Planning Assistant</p>',
    unsafe_allow_html=True
)

st.divider()

st.subheader("🌍 Plan Your Dream Trip")


# =====================================
# Input Section
# =====================================

col1, col2 = st.columns(2)

with col1:
    origin = st.text_input(
        "📍 Starting Location",
        "Rajahmundry"
    )

    destination = st.text_input(
        "🏝️ Destination",
        "Goa"
    )

    days = st.number_input(
        "📅 Number of Days",
        min_value=1,
        value=3
    )

    budget = st.number_input(
        "💰 Total Budget (₹)",
        min_value=1,
        value=15000
    )

with col2:
    travelers = st.number_input(
        "👥 Number of Travelers",
        min_value=1,
        value=2
    )

    transport = st.selectbox(
        "🚆 Preferred Transport",
        ["train", "bus", "flight", "car"]
    )

    interests = st.multiselect(
        "❤️ Your Interests",
        [
            "beaches",
            "food",
            "sightseeing",
            "adventure",
            "nature",
            "temples",
            "history",
            "shopping"
        ],
        default=[
            "beaches",
            "food",
            "sightseeing"
        ]
    )


st.divider()


# =====================================
# Generate Trip
# =====================================

if st.button(
    "✨ Generate My Trip",
    use_container_width=True
):

    if not origin.strip() or not destination.strip():
        st.error(
            "Please enter both origin and destination."
        )

    elif not interests:
        st.error(
            "Please select at least one interest."
        )

    else:

        trip_data = {
            "origin": origin.strip(),
            "destination": destination.strip(),
            "days": int(days),
            "budget": float(budget),
            "travelers": int(travelers),
            "interests": interests,
            "transport_preferences": [transport]
        }

        try:

            with st.spinner(
                "🤖 AI Agents are planning your trip. Please wait..."
            ):

                response = requests.post(
                    API_URL,
                    json=trip_data,
                    timeout=300
                )

                response.raise_for_status()

                data = response.json()

            if not data.get("success"):

                st.error(
                    data.get(
                        "message",
                        "Trip planning failed."
                    )
                )

            else:

                st.success(
                    "🎉 Your trip plan is ready!"
                )

                st.divider()


                # =====================================
                # Trip Overview
                # =====================================

                st.subheader("📌 Trip Overview")

                a, b, c, d = st.columns(4)

                a.metric("Origin", origin)

                b.metric("Destination", destination)

                c.metric("Duration", f"{days} Days")

                d.metric("Budget", f"₹{budget:,.0f}")


                st.divider()


                # =====================================
                # Agent Status
                # =====================================

                st.subheader(
                    "🤖 Multi-Agent Execution"
                )

                agent_status = data.get(
                    "agent_status",
                    {}
                )

                agent_cols = st.columns(3)

                for index, (agent, status) in enumerate(
                    agent_status.items()
                ):

                    with agent_cols[index % 3]:

                        if status == "completed":

                            st.success(
                                f"✅ {agent.title()}\n\n"
                                f"{status.title()}"
                            )

                        else:

                            st.warning(
                                f"⚠️ {agent.title()}\n\n"
                                f"{status.title()}"
                            )


                st.divider()


                # =====================================
                # Budget Allocation
                # =====================================

                st.subheader(
                    "💰 Budget Allocation"
                )

                allocation = data.get(
                    "budget",
                    {}
                ).get(
                    "allocation",
                    {}
                )

                if allocation:

                    budget_cols = st.columns(3)

                    for index, (category, amount) in enumerate(
                        allocation.items()
                    ):

                        with budget_cols[index % 3]:

                            st.metric(
                                category.replace(
                                    "_", " "
                                ).title(),
                                f"₹{amount:,.2f}"
                            )

                    total_allocated = sum(
                        allocation.values()
                    )

                    st.info(
                        f"Total Allocated: ₹{total_allocated:,.2f}"
                    )

                else:

                    st.info(
                        "No budget allocation available."
                    )


                st.divider()


                # =====================================
                # Transport Recommendations
                # =====================================

                st.subheader(
                    "🚆 Transport Recommendations"
                )

                transport_data = data.get(
                    "transport",
                    {}
                )

                transport_text = clean_ai_text(
                    transport_data.get(
                        "recommendations",
                        ""
                    )
                )

                if transport_text.strip():

                    st.markdown(transport_text)

                else:

                    st.info(
                        "No transport recommendations available."
                    )


                st.divider()


                # =====================================
                # Destination Analysis
                # =====================================

                st.subheader(
                    "🏝️ Destination Analysis"
                )

                destination_data = data.get(
                    "destination_analysis",
                    {}
                )

                destination_text = clean_ai_text(
                    destination_data.get(
                        "analysis",
                        ""
                    )
                )

                with st.expander(
                    "Explore Destination Details",
                    expanded=True
                ):

                    if destination_text.strip():

                        st.markdown(destination_text)

                    else:

                        st.info(
                            "No destination analysis available."
                        )


                # =====================================
                # Travel Research
                # =====================================

                st.subheader(
                    "🔍 Travel Research"
                )

                research_text = clean_ai_text(
                    data.get("research", "")
                )

                with st.expander(
                    "View Research Results",
                    expanded=False
                ):

                    if research_text.strip():

                        st.markdown(research_text)

                    else:

                        st.info(
                            "No research available."
                        )


                # =====================================
                # Travel Itinerary
                # =====================================

                st.subheader(
                    "🗓️ Your Travel Itinerary"
                )

                itinerary = data.get(
                    "itinerary",
                    {}
                )

                itinerary_text = clean_ai_text(
                    itinerary.get(
                        "plan",
                        ""
                    )
                )

                if itinerary_text.strip():

                    st.markdown(itinerary_text)

                else:

                    st.info(
                        "No itinerary available."
                    )


                # =====================================
                # Complete AI Response
                # =====================================

                with st.expander(
                    "View Complete AI Response (JSON)"
                ):

                    st.json(data)


                st.balloons()


        # =====================================
        # Error Handling
        # =====================================

        except requests.exceptions.ConnectionError:

            st.error(
                "Cannot connect to backend. "
                "Please start your FastAPI server first."
            )

        except requests.exceptions.Timeout:

            st.error(
                "The trip planning request took too long. "
                "Please try again."
            )

        except requests.exceptions.RequestException as error:

            st.error(
                f"API Error: {error}"
            )

        except Exception as error:

            st.error(
                f"Unexpected Error: {error}"
            )


# =====================================
# Footer
# =====================================

st.divider()

st.markdown(
    "<center>Built with ❤️ using Streamlit, FastAPI, "
    "LangGraph and AI Agents</center>",
    unsafe_allow_html=True
)
