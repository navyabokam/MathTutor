from fastapi import APIRouter

from app.core.config import settings
from app.models.student import QuizRequest, QuizSubmission, StudentRepository
from app.services.ai_service import AIExplanationService

router = APIRouter(prefix="/api", tags=["Quiz"])

repo = StudentRepository(settings.database_path)
ai_service = AIExplanationService()


@router.post("/quiz/generate")
def generate_quiz(payload: QuizRequest):
    """Generate a quiz from Gemini based on topic and class level."""
    questions = ai_service.generate_quiz(
        topic=payload.topic,
        grade_level=payload.grade_level,
        count=payload.number_of_questions,
    )
    return {"questions": questions}


@router.post("/quiz/submit")
def submit_quiz(payload: QuizSubmission):
    """Store quiz score for student progress tracking."""
    repo.save_quiz_score(
        student_id=payload.student_id,
        topic=payload.topic,
        score=payload.score,
        total=payload.total,
        attempt_details=payload.attempt_details,
    )

    progress = repo.get_progress_summary(payload.student_id)
    feedback = ai_service.generate_quiz_feedback(
        topic=payload.topic,
        score=payload.score,
        total=payload.total,
        topic_performance=progress.get("topic_performance", []),
    )

    return {
        "message": "Quiz score saved successfully.",
        "score": payload.score,
        "total": payload.total,
        "accuracy_percentage": round((payload.score / payload.total) * 100, 2)
        if payload.total
        else 0,
        "feedback": feedback,
        "progress": progress,
    }


@router.get("/students/{student_id}/progress")
def get_student_progress(student_id: str):
    """Return student's score summary and latest attempts."""
    return repo.get_progress_summary(student_id)
