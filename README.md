# TripPilotAI
### AI-Powered Multi-Agent Travel Planning System

TripPilotAI is an intelligent travel planning application that leverages a multi-agent AI architecture to generate personalized travel plans based on user preferences, budget constraints, destination, trip duration, and transportation requirements.

The system coordinates multiple specialized AI agents to handle travel research, destination recommendations, budget allocation, transportation planning, and itinerary generation through a unified application.

---

## Overview

Traditional travel planning often requires users to research multiple sources, compare transportation options, estimate expenses, and organize daily activities manually.

TripPilotAI simplifies this process by combining specialized AI agents into a coordinated workflow, enabling users to generate structured and personalized travel plans from a single interface.

## Key Features

- **Multi-Agent Orchestration:** Coordinates multiple specialized agents to complete different travel planning tasks.
- **AI-Powered Research:** Generates destination-related travel insights using Large Language Models.
- **Destination Intelligence:** Provides destination recommendations based on user interests.
- **Intelligent Budget Allocation:** Distributes the available travel budget across expense categories.
- **Transportation Planning:** Suggests transportation options based on trip requirements and preferences.
- **Personalized Itinerary Generation:** Creates structured, day-wise travel schedules.
- **LLM Fallback Mechanism:** Supports alternative model providers to improve application resilience.
- **Interactive User Interface:** Enables users to submit travel requirements and view generated plans through Streamlit.

## System Architecture

TripPilotAI follows a modular architecture that separates the user interface, backend API, agent orchestration, and LLM integration.

```text
                USER
                  |
                  v
        STREAMLIT FRONTEND
                  |
                  v
             FASTAPI
             BACKEND
                  |
                  v
          COORDINATOR AGENT
                  |
        +---------+---------+
        |         |         |
        v         v         v
     RESEARCH  DESTINATION BUDGET
      AGENT      AGENT     AGENT
        |         |         |
        +---------+---------+
                  |
                  v
           TRANSPORT AGENT
                  |
                  v
           ITINERARY AGENT
                  |
                  v
          FINAL TRAVEL PLAN
                  |
                  v
          STREAMLIT DISPLAY

       LLM INTEGRATION LAYER
          GROQ / GEMINI
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| API Communication | REST API |
| AI Integration | LangChain |
| Primary LLM Provider | Groq |
| Fallback LLM Provider | Google Gemini |
| Version Control | Git, GitHub |

## Agent Responsibilities

| Agent | Description |
|---|---|
| Coordinator Agent | Manages the overall agent execution workflow |
| Research Agent | Generates travel-related research |
| Destination Agent | Handles destination recommendations |
| Budget Agent | Calculates and allocates travel expenses |
| Transport Agent | Handles transportation planning |
| Itinerary Agent | Generates the final day-wise itinerary |

## Application Workflow

1. **User Input:** Collects origin, destination, budget, duration, number of travelers, interests, and transportation preferences.
2. **API Request:** Sends the trip information from the Streamlit frontend to the FastAPI backend.
3. **Agent Coordination:** The Coordinator Agent manages the execution workflow.
4. **Specialized Processing:** Individual agents perform their assigned travel planning tasks.
5. **LLM Processing:** The LLM integration layer generates AI-powered responses using the configured model provider.
6. **Final Response:** The backend combines the agent outputs and returns the travel plan to the frontend.

## Project Structure

```text
TripPilotAI/
│
├── backend/
│   ├── agents/
│   │   ├── coordinator.py
│   │   ├── research.py
│   │   ├── destination.py
│   │   ├── budget.py
│   │   ├── transport.py
│   │   └── itinerary.py
│   │
│   ├── services/
│   │   └── llm_service.py
│   │
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: Update the filenames above if your actual project uses different names.*

## Installation and Execution

### Prerequisites

- Python 3.10 or later
- pip
- Git
- Groq API key
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/Purnima767/TripPilotAI.git
cd TripPilotAI
```

### 2. Create and Activate Virtual Environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
```

Use your own API credentials. Keep `.env` excluded from version control.

### 5. Start the Backend Server

```bash
python -m uvicorn backend.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Interactive API Documentation:

`http://127.0.0.1:8000/docs`

### 6. Launch the Frontend

Open a separate terminal and execute:

```bash
python -m streamlit run frontend/app.py
```

The application will open in your browser.

## Example Request

The following example represents a sample travel planning request:

```json
{
  "origin": "Rajahmundry",
  "destination": "Goa",
  "budget": 15000,
  "days": 3,
  "travelers": 2,
  "interests": [
    "beaches",
    "food",
    "sightseeing"
  ],
  "transport_preferences": [
    "train"
  ]
}
```

## Engineering Highlights

- Modular separation of frontend, backend, agents, and LLM services.
- Task-specific agent responsibilities.
- Centralized coordination of the travel planning workflow.
- REST API-based communication between frontend and backend.
- LLM provider fallback integration.
- Structured travel planning based on user-provided constraints.

## Future Enhancements

- Real-time flight and hotel integrations.
- Live weather and destination information.
- Interactive maps and route optimization.
- Persistent user profiles and saved itineraries.
- PDF export of travel plans.
- Real-time travel expense tracking.

## Author

**Naga Purnima Tatikonda**

Computer Science and Engineering

GitHub: [Purnima767](https://github.com/Purnima767)

---

*Developed as an AI-powered application exploring multi-agent systems, LLM integration, and intelligent travel planning.*
