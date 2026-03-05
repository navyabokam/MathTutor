from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.quiz import router as quiz_router
from app.core.config import settings


app = FastAPI(title=settings.app_name, version=settings.app_version)

# Allow React frontend to call backend during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(quiz_router)
app.include_router(auth_router)


@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "AI Math Tutor backend is running."}
