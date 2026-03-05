from fastapi import APIRouter

from app.core.config import settings
from app.models.student import LoginRequest, RegisterRequest, StudentRepository

router = APIRouter(tags=["Auth"])

repo = StudentRepository(settings.database_path)


@router.post("/register")
def register(payload: RegisterRequest):
    """Register a new student account."""
    result = repo.register_student(
        student_id=payload.student_id,
        name=payload.name,
        password=payload.password,
        grade=payload.grade,
    )
    return result


@router.post("/login")
def login(payload: LoginRequest):
    """Validate student credentials and return student profile."""
    return repo.login_student(student_id=payload.student_id, password=payload.password)
