
import streamlit as st

st.set_page_config(page_title="TripPilot Test", layout="wide")

st.title("✈️ TripPilotAI")
st.subheader("Your intelligent travel planner")

st.success("The TripPilotAI interface is working!")

destination = st.text_input("Where would you like to travel?")

if st.button("Explore"):
    st.write(f"Let's plan your trip to {destination}!")
