import json
import sqlite3
from hashlib import sha256
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body for student chat messages."""

    student_id: str = Field(..., description="Unique ID for each student")
    question: str = Field(..., min_length=1, description="Student's math question")


class ChatResponse(BaseModel):
    """Response body returned by the chat API."""

    answer: str
    used_context: List[str] = []


class QuizRequest(BaseModel):
    """Request body for quiz generation."""

    student_id: str
    topic: str
    grade_level: int = Field(..., ge=6, le=10)
    number_of_questions: int = Field(default=5, ge=1, le=10)


class QuizSubmission(BaseModel):
    """Request body for submitting quiz scores."""

    student_id: str
    topic: str
    score: int
    total: int
    attempt_details: List[Dict[str, Any]] = []


class RegisterRequest(BaseModel):
    """Request body for student registration."""

    student_id: str = Field(..., min_length=3)
    name: str = Field(..., min_length=2)
    password: str = Field(..., min_length=4)
    grade: int = Field(..., ge=6, le=10)


class LoginRequest(BaseModel):
    """Request body for student login."""

    student_id: str
    password: str


class StudentRepository:
    """Handles SQLite operations for chat history and quiz progress."""

    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database_path)

    def _initialize_database(self) -> None:
        """Create required tables if they do not exist."""
        with self._connect() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    grade INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS quiz_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    attempt_details TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL
                )
                """
            )

            quiz_columns = {
                row[1]
                for row in cursor.execute("PRAGMA table_info(quiz_scores)").fetchall()
            }
            if "attempt_details" not in quiz_columns:
                cursor.execute(
                    """
                    ALTER TABLE quiz_scores
                    ADD COLUMN attempt_details TEXT NOT NULL DEFAULT '[]'
                    """
                )
            connection.commit()

    def _hash_password(self, password: str) -> str:
        """Create deterministic hash for stored password values."""
        return sha256(password.encode("utf-8")).hexdigest()

    def register_student(self, student_id: str, name: str, password: str, grade: int) -> Dict[str, Any]:
        """Create a new student record used for login and profile context."""
        with self._connect() as connection:
            cursor = connection.cursor()
            existing = cursor.execute(
                "SELECT student_id FROM students WHERE student_id = ?",
                (student_id,),
            ).fetchone()

            if existing:
                return {"success": False, "message": "Student ID already exists."}

            cursor.execute(
                """
                INSERT INTO students (student_id, name, password_hash, grade, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    student_id,
                    name,
                    self._hash_password(password),
                    grade,
                    datetime.utcnow().isoformat(),
                ),
            )
            connection.commit()

        return {
            "success": True,
            "student": {"student_id": student_id, "name": name, "grade": grade},
        }

    def login_student(self, student_id: str, password: str) -> Dict[str, Any]:
        """Validate student credentials and return profile details."""
        with self._connect() as connection:
            cursor = connection.cursor()
            student = cursor.execute(
                """
                SELECT student_id, name, grade, password_hash
                FROM students
                WHERE student_id = ?
                """,
                (student_id,),
            ).fetchone()

        if not student:
            return {"success": False, "message": "Student not found."}

        password_hash = self._hash_password(password)
        if student[3] != password_hash:
            return {"success": False, "message": "Incorrect password."}

        return {
            "success": True,
            "student": {
                "student_id": student[0],
                "name": student[1],
                "grade": student[2],
            },
        }

    def save_chat(self, student_id: str, question: str, answer: str) -> None:
        """Save each student chat message for learning analytics."""
        with self._connect() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO chat_history (student_id, question, answer, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (student_id, question, answer, datetime.utcnow().isoformat()),
            )
            connection.commit()

    def save_quiz_score(
        self,
        student_id: str,
        topic: str,
        score: int,
        total: int,
        attempt_details: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Store quiz score to track student progress over time."""
        details_json = json.dumps(attempt_details or [], ensure_ascii=False)
        with self._connect() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO quiz_scores (student_id, topic, score, total, attempt_details, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (student_id, topic, score, total, details_json, datetime.utcnow().isoformat()),
            )
            connection.commit()

    def get_recent_history(self, student_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Return recent chats for conversational continuity."""
        with self._connect() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT question, answer, created_at
                FROM chat_history
                WHERE student_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (student_id, limit),
            )
            rows = cursor.fetchall()

        return [
            {"question": row[0], "answer": row[1], "created_at": row[2]}
            for row in rows
        ]

    def get_progress_summary(self, student_id: str) -> Dict[str, Any]:
        """Compute average quiz performance and return all quiz attempts."""
        with self._connect() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT topic, score, total, attempt_details, created_at
                FROM quiz_scores
                WHERE student_id = ?
                ORDER BY id DESC
                """,
                (student_id,),
            )
            latest_attempts = cursor.fetchall()

        attempt_items = [
            {
                "topic": row[0],
                "score": row[1],
                "total": row[2],
                "questions": safe_json_load(row[3], []),
                "created_at": row[4],
                "percentage": round((row[1] / row[2]) * 100, 2) if row[2] else 0,
            }
            for row in latest_attempts
        ]

        if not attempt_items:
            return {"average_percentage": 0, "attempts": [], "topic_performance": []}

        average_percentage = round(
            sum(item["percentage"] for item in attempt_items) / len(attempt_items), 2
        )

        with self._connect() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT topic, AVG(CAST(score AS FLOAT) / total * 100.0) AS avg_percentage
                FROM quiz_scores
                WHERE student_id = ?
                GROUP BY topic
                ORDER BY topic ASC
                """,
                (student_id,),
            )
            topic_rows = cursor.fetchall()

        topic_performance = [
            {"topic": row[0], "percentage": round(row[1], 2) if row[1] else 0}
            for row in topic_rows
        ]

        return {
            "average_percentage": average_percentage,
            "attempts": attempt_items,
            "topic_performance": topic_performance,
        }


def safe_json_load(text: str, default: Optional[Any] = None) -> Any:
    """Small utility helper for safely parsing JSON output from AI responses."""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default
