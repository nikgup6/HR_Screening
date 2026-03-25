# Fully Agentic HR Screening AI System (Frontend)

## Overview
This is a responsive, aesthetically pleasing React single-page application built on Vite. It interfaces with the FastAPI backend to visualize the Multi-Agent System screening flow.

## Steps to Execute the Project and Test

The database connection logic (using Motor for MongoDB) is fully implemented in the backend. By default it uses `mongodb://localhost:27017/`. Since you are testing with MongoDB Compass locally, it will track results inside a new database called `hr_screening_db`.

### 1. Start the Backend (FastAPI + LangGraph)
1. Open a terminal and navigate to: `c:\Users\NIKUNJ\Downloads\HR_A\backend`
2. Activate your Virtual Environment: `venv\Scripts\activate`
3. Be sure you've added your `GROQ_API_KEY` to the `backend/.env` file.
4. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```
   *(Ensure MongoDB Compass is open & MongoDB daemon is running in the background).*

### 2. Start the Frontend (Vite + React)
1. Open a second terminal and navigate to: `c:\Users\NIKUNJ\Downloads\HR_A\frontend`
2. Install the necessary Node packages (such as react, lucide-react, etc):
   ```bash
   npm install
   ```
3. Run the frontend development server:
   ```bash
   npm run dev
   ```
4. Open your browser and navigate to the local URL (it will typically be `http://localhost:3000` or `http://localhost:5173`).

### 3. Testing the System
1. On the web application, type in a Sample Candidate Name.
2. Select **Advanced Level** to trigger the full Multi-Agent Flow.
3. Paste a sample Resume and Job Description. You can optionally add GitHub and LinkedIn URLs.
4. Click **Run Automated Screening**.
5. The frontend will hit `http://localhost:8000/api/v1/screen/advanced`.
6. LangGraph will coordinate multiple LLM agents to extract data, cross-reference, and make a final scoring decision.
7. MongoDB will store the final analysis directly.
8. The UI will render the results using interactive scoring rings, highlighting strengths, weaknesses, the final AI Explanation Summary, and Risk Level.
