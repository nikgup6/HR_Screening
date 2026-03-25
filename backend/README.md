# Fully Agentic HR Screening AI System (Backend)

## Overview
This is the backend for the multi-level agentic AI system for HR Screening. It features:
- **FastAPI** for robust, asynchronous API endpoints.
- **LangGraph & LangChain** to coordinate multi-agent workflows (Basic, Intermediate, Advanced).
- **Groq LLM** default connection (with Mixtral).
- **MongoDB** integration using `motor` for asynchronous document storage.

## Pre-requisites
- Python 3.10+
- MongoDB Compass or MongoDB Atlas (running instance)
- Groq API Key (or fallback to Gemini/OpenAI)

## Setup Instructions

1. **Virtual Environment**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Mac/Linux:
   # source venv/bin/activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Setup**:
   Open the `.env` file and fill in your keys:
   ```env
   GROQ_API_KEY=your_groq_key_here
   MONGODB_URI=mongodb://localhost:27017/ # Change if using Atlas
   ```

4. **Run the Application**:
   ```bash
   uvicorn app.main:app --reload
   ```
   The API will be available at `http://localhost:8000`.
   Swagger UI Docs: `http://localhost:8000/docs`

## API Usage Example
To test the Basic level screening, you can send a `POST` request to `/api/v1/screen/basic`:

```json
{
  "candidate_name": "John Doe",
  "resume_text": "Experienced Python developer with 5 years in backend design using FastAPI and MongoDB. Strong background in creating microservices.",
  "job_description_text": "Looking for a Senior Backend Developer with 4+ years of Python and FastAPI experience. Must know NoSQL databases."
}
```

The system will synchronously invoke the LangGraph workflow, extract skills, compare them, and persist the structured results in your MongoDB database before returning the JSON evaluation to you.
