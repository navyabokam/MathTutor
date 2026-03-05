from fastapi import APIRouter

from app.core.config import settings
from app.models.student import ChatRequest, ChatResponse, StudentRepository
from app.services.ai_service import AIExplanationService
from app.services.math_solver import MathSolverService
from app.services.rag_service import RAGService

router = APIRouter(prefix="/api", tags=["Chat"])

repo = StudentRepository(settings.database_path)
math_solver = MathSolverService()
ai_service = AIExplanationService()
rag_service = RAGService()


@router.post("/chat", response_model=ChatResponse)
def chat_with_tutor(payload: ChatRequest) -> ChatResponse:
    """Main chat endpoint: RAG retrieval + SymPy solver + Gemini explanation."""
    question = payload.question.strip()

    # Retrieve textbook context from FAISS.
    context_chunks = rag_service.retrieve_context(question)

    # Generate symbolic steps only when question looks like an equation-solving task.
    looks_like_math_problem = "solve" in question.lower() or "=" in question
    math_steps = math_solver.solve_with_steps(question)["steps"] if looks_like_math_problem else []

    # Create student-friendly final response.
    answer = ai_service.explain(question, context_chunks, math_steps)

    # Persist chat for progress tracking.
    repo.save_chat(payload.student_id, question, answer)

    return ChatResponse(answer=answer, used_context=context_chunks)


@router.get("/students/{student_id}/history")
def get_history(student_id: str):
    """Return recent chat messages of a student."""
    return repo.get_recent_history(student_id)
