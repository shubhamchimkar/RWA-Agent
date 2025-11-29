# RWA Advisor Agent

An AI-powered agent that analyzes Real World Assets (RWAs) like stablecoins and tokenized stocks to provide investment advice and risk assessments.

## Features

-   **Analysis Agent**: Scrapes and analyzes data to calculate scores and assess risk.
-   **Advisor Agent**: Uses GPT-4o to provide natural language recommendations based on data.
-   **RAG Pipeline**: Retrieves relevant asset data from a vector store (ChromaDB).
-   **Chat UI**: A modern, responsive React frontend for interacting with the agent.

## Project Structure

```
rwa4/
├── backend/            # Python backend (FastAPI, Agents, ChromaDB)
│   ├── api.py          # FastAPI entry point
│   ├── agents/         # Agent logic
│   ├── tests/          # Test scripts
│   └── venv/           # Python virtual environment
├── frontend/           # React frontend (Vite + Tailwind CSS)
└── README.md           # This file
```

## Prerequisites

-   Python 3.10+
-   Node.js 16+
-   OpenAI API Key (set in `backend/.env`)

## Setup & Run

### 1. Backend

Navigate to the backend directory and activate the virtual environment (if not already active):

```bash
cd backend
# If venv is not set up:
# python3 -m venv venv
# source venv/bin/activate
# pip install -r requirements.txt

# Run the API
../venv/bin/python api.py
```

The API will start at `http://localhost:8000`.

### 2. Frontend

Navigate to the frontend directory and start the development server:

```bash
cd frontend
npm install # Only first time
npm run dev
```

The UI will be accessible at `http://localhost:5173`.

## Usage

1.  Open the frontend in your browser.
2.  Ask questions like:
    -   "Is USDC safe?"
    -   "Analyze Tether for me."
    -   "What is the risk of Exodus stock?"

## License

MIT
