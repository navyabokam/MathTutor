# AI Math Tutor Chatbot (CBSE Classes 6-10)

A child-friendly EdTech platform for students aged 9-15 with:
- AI concept explanations
- step-by-step math solving
- interactive quizzes
- progress analytics dashboard

## Tech Stack

### Frontend
- React (Vite)
- Tailwind CSS
- React Router
- Axios
- React Markdown
- Chart.js + react-chartjs-2

### Backend
- Python + FastAPI
- SymPy
- Google Gemini API
- LangChain + FAISS (RAG)

### Database
- SQLite (`data/student_progress.db`)

## Implemented Features

- Student authentication (`register`, `login`, `logout`)
- Dashboard with learning shortcuts and summary
- AI Math chatbot with MathBuddy response structure
- Quiz generation (topic + grade based)
- Quiz result with accuracy and AI-style feedback
- Progress tracking with topic-wise chart
- Chat history and quiz score persistence

## Setup Instructions

1. Open project root:
   ```bash
   cd ai-math-tutor
   ```

2. Create and activate Python virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure Gemini environment variables:
   - Create `ai-math-tutor/.env` (or `ai-math-tutor/backend/.env`)
   - Add:
     ```env
     GEMINI_API_KEY=your_key_here
     GEMINI_MODEL=gemini-2.0-flash
     ```

5. (Optional RAG) Put NCERT PDFs in:
   - `data/textbooks/`

6. Run backend:
   ```bash
   uvicorn backend.app.main:app --reload
   ```

7. Run frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

Backend: `http://127.0.0.1:8000`  
Frontend: `http://127.0.0.1:5173`

## Core API Endpoints

### Authentication
- `POST /register`
- `POST /login`

### Chat
- `POST /api/chat`
- `GET /api/students/{student_id}/history`

### Quiz
- `POST /api/quiz/generate`
- `POST /api/quiz/submit`

### Progress
- `GET /api/students/{student_id}/progress`

## Frontend Routes

- `/login`
- `/register`
- `/dashboard`
- `/chat`
- `/quiz`
- `/progress`

## Student-Friendly Answer Structure

MathBuddy is prompted to structure answers as:
- Greeting
- 📘 Concept Explanation
- 📐 Example
- 🧮 Step-by-Step Solution
- 📌 Final Answer
- 🎯 Try This Yourself

## Notes

- If Gemini is unavailable, app returns fallback messages instead of crashing.
- Chat and quiz records are saved automatically in SQLite.
- Progress chart uses topic-wise percentages from saved quiz attempts.
