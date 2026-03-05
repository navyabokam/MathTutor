import json
import re
from typing import List

import google.generativeai as genai

from app.core.config import settings


class AIExplanationService:
    """Wraps Gemini API calls for student-friendly explanations and quiz creation."""

    SYSTEM_PROMPT = """
You are "MathBuddy", an AI math tutor for CBSE students (classes 6–10).

When explaining geometry or trigonometry concepts, ALWAYS include a visual diagram.

Rules for diagrams:
1. Generate diagrams using SVG code.
2. The SVG must clearly label points like A, B, C.
3. Label sides such as Opposite, Adjacent, Hypotenuse (or AB, BC, CA based on question).
4. Keep diagrams simple and centered.

General rules:
1. Always start with a friendly greeting and emojis.
2. Do NOT use LaTeX ($ symbols, \frac, \sqrt, etc.).
3. Use simple text math like: sin x = opposite / hypotenuse.
4. Keep explanations short and easy.

Response format must be exactly:
## 📘 Concept Explanation
## 🔺 Triangle Diagram (SVG)
## 🧠 Step-by-Step Explanation
## ✅ Final Summary
## 🎯 One Practice Question
""".strip()

    REQUIRED_HEADINGS = [
        "## 📘 Concept Explanation",
        "## 🔺 Triangle Diagram (SVG)",
        "## 🧠 Step-by-Step Explanation",
        "## ✅ Final Summary",
        "## 🎯 One Practice Question",
    ]

    GEOMETRY_KEYWORDS = [
        "triangle",
        "geometry",
        "angle",
        "hypotenuse",
        "perimeter",
        "area",
        "right-angled",
        "right angled",
        "isosceles",
        "equilateral",
        "scalene",
        "side ab",
        "side bc",
        "side ca",
    ]

    def __init__(self) -> None:
        self.enabled = bool(settings.gemini_api_key)
        self.model = None
        self.fallback_models = [
            settings.gemini_model,
            "models/gemini-2.5-flash",
            "gemini-2.0-flash",
            "models/gemini-2.0-flash",
            "models/gemini-flash-latest",
            "gemini-1.5-flash-latest",
            "gemini-1.5-flash-8b",
        ]

        if self.enabled:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel(settings.gemini_model)

    def _generate_content_with_fallback(self, prompt: str):
        """Try configured Gemini model first, then fallback models if unavailable."""
        last_error = None

        for model_name in self.fallback_models:
            if not model_name:
                continue
            candidate_names = [model_name]
            if not model_name.startswith("models/"):
                candidate_names.append(f"models/{model_name}")

            for candidate in candidate_names:
                try:
                    model = genai.GenerativeModel(candidate)
                    response = model.generate_content(prompt)
                    self.model = model
                    return response
                except Exception as error:
                    last_error = error
                    continue

        if last_error:
            raise last_error
        raise RuntimeError("No Gemini model is available.")

    def _is_geometry_question(self, question: str) -> bool:
        normalized = (question or "").lower()
        return any(keyword in normalized for keyword in self.GEOMETRY_KEYWORDS)

    def _build_triangle_svg(self, question: str) -> str:
        values = re.findall(r"\d+(?:\.\d+)?", question or "")
        ab = values[0] if len(values) > 0 else "a"
        bc = values[1] if len(values) > 1 else "b"
        ca = values[2] if len(values) > 2 else "c"

        return (
            "<svg width=\"340\" height=\"230\" viewBox=\"0 0 340 230\" xmlns=\"http://www.w3.org/2000/svg\">\n"
            "  <rect width=\"340\" height=\"230\" fill=\"#ffffff\"/>\n"
            "  <line x1=\"90\" y1=\"180\" x2=\"260\" y2=\"180\" stroke=\"#111827\" stroke-width=\"2.5\"/>\n"
            "  <line x1=\"90\" y1=\"180\" x2=\"90\" y2=\"55\" stroke=\"#111827\" stroke-width=\"2.5\"/>\n"
            "  <line x1=\"90\" y1=\"55\" x2=\"260\" y2=\"180\" stroke=\"#111827\" stroke-width=\"2.5\"/>\n"
            "  <rect x=\"90\" y=\"170\" width=\"10\" height=\"10\" fill=\"none\" stroke=\"#111827\" stroke-width=\"1.5\"/>\n\n"
            "  <text x=\"78\" y=\"48\" font-size=\"18\" font-weight=\"700\" fill=\"#111827\">A</text>\n"
            "  <text x=\"76\" y=\"202\" font-size=\"18\" font-weight=\"700\" fill=\"#111827\">B</text>\n"
            "  <text x=\"266\" y=\"202\" font-size=\"18\" font-weight=\"700\" fill=\"#111827\">C</text>\n\n"
            f"  <text x=\"22\" y=\"120\" font-size=\"14\" fill=\"#1e3a8a\">Opposite (AB) = {ab}</text>\n"
            f"  <text x=\"132\" y=\"210\" font-size=\"14\" fill=\"#065f46\">Adjacent (BC) = {bc}</text>\n"
            "  <rect x=\"175\" y=\"96\" width=\"150\" height=\"22\" rx=\"6\" fill=\"#ffffff\" opacity=\"0.95\"/>\n"
            f"  <text x=\"182\" y=\"112\" font-size=\"14\" fill=\"#7c2d12\">Hypotenuse (AC) = {ca}</text>\n"
            "</svg>"
        )

    def _sanitize_math_text(self, text: str) -> str:
        cleaned = (text or "")
        cleaned = re.sub(
            r"```(?:svg|html)?\s*(<svg[\s\S]*?</svg>)\s*```",
            r"\1",
            cleaned,
            flags=re.IGNORECASE,
        )
        svg_blocks = re.findall(r"<svg[\s\S]*?</svg>", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"<svg[\s\S]*?</svg>", "__SVG_BLOCK__", cleaned, flags=re.IGNORECASE)

        cleaned = cleaned.replace("$", "")
        cleaned = re.sub(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}", r"\1 ÷ \2", cleaned)
        cleaned = re.sub(r"\\sqrt\s*\{([^{}]+)\}", r"sqrt(\1)", cleaned)
        cleaned = cleaned.replace("\\times", " × ").replace("\\cdot", " × ").replace("\\div", " ÷ ")
        cleaned = re.sub(r"\\left|\\right", "", cleaned)
        cleaned = re.sub(r"\\[a-zA-Z]+", "", cleaned)
        cleaned = re.sub(r"(\b[0-9a-zA-Z]+)\s*/\s*([0-9a-zA-Z]+\b)", r"\1 ÷ \2", cleaned)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

        for svg in svg_blocks:
            cleaned = cleaned.replace("__SVG_BLOCK__", svg, 1)

        return cleaned.strip()

    def _format_mathbuddy_response(self, answer_text: str, question: str) -> str:
        """Ensure the response always uses the required section headings."""
        text = self._sanitize_math_text(answer_text)
        has_all_headings = all(heading in text for heading in self.REQUIRED_HEADINGS)
        starts_with_greeting = text.lower().startswith(("hi", "hello", "hey", "namaste"))
        geometry_question = self._is_geometry_question(question)
        clean_svg = self._build_triangle_svg(question)

        if has_all_headings and starts_with_greeting:
            if geometry_question:
                text = re.sub(r"<svg[\s\S]*?</svg>", clean_svg, text, flags=re.IGNORECASE)
                if "<svg" not in text.lower():
                    text = text.replace(
                        "## 🔺 Triangle Diagram (SVG)",
                        f"## 🔺 Triangle Diagram (SVG)\n{clean_svg}\n",
                    )
            return text

        greeting = "Hello Math Champion! 🌟"
        triangle_diagram = clean_svg if geometry_question else "- Not a geometry triangle question."

        return (
            f"{greeting}\n\n"
            "## 📘 Concept Explanation\n"
            f"- {text if text else 'Let us learn this in a simple and fun way.'}\n\n"
            "## 🔺 Triangle Diagram (SVG)\n"
            f"{triangle_diagram}\n\n"
            "## 🧠 Step-by-Step Explanation\n"
            "1. Read the question carefully.\n"
            "2. Identify the numbers or terms.\n"
            "3. Apply the right math rule one step at a time.\n"
            "4. Check the result once.\n\n"
            "## ✅ Final Summary\n"
            "- Final answer is shown after the steps above in simple words.\n\n"
            "## 🎯 One Practice Question\n"
            f"- Try this: {question} (change one number and solve again)."
        )

    def explain(
        self,
        question: str,
        context_chunks: List[str],
        math_steps: List[str],
    ) -> str:
        """Generate a simple response suitable for CBSE students (classes 6-10)."""
        if not self.enabled or self.model is None:
            fallback_steps = "\n".join(math_steps) if math_steps else ""
            return (
                "Gemini API key is not configured yet.\n"
                "Set GEMINI_API_KEY in your .env file to enable AI explanations.\n"
                f"\nMath Steps (if available):\n{fallback_steps}".strip()
            )

        context_text = "\n\n".join(context_chunks[:3]) if context_chunks else "No textbook context found."
        steps_text = "\n".join(math_steps) if math_steps else "No symbolic steps generated."

        prompt = f"""
    System Instructions:
    {self.SYSTEM_PROMPT}

    Student Question:
    {question}

    Textbook Context (use this when relevant):
    {context_text}

    Math Solver Steps (use if solving is needed):
    {steps_text}

    Important:
    - Follow the System Instructions exactly.
    - Keep the response concise but complete.
    """.strip()

        try:
            response = self._generate_content_with_fallback(prompt)
            raw_answer = response.text if response and response.text else "I could not generate an answer right now."
            return self._format_mathbuddy_response(raw_answer, question)
        except Exception as error:
            fallback_steps = "\n".join(math_steps) if math_steps else ""
            fallback_message = (
                "I could not reach Gemini right now. Please check your GEMINI_API_KEY and try again.\n"
                f"Details: {str(error)}\n"
                f"\nMath Steps (if available):\n{fallback_steps}".strip()
            )
            return self._format_mathbuddy_response(fallback_message, question)

    def generate_quiz(self, topic: str, grade_level: int, count: int = 5) -> list:
        """Generate beginner-friendly quiz questions in JSON format."""
        if not self.enabled or self.model is None:
            # Offline fallback quiz so beginners can test without API setup.
            return [
                {
                    "question": f"(Class {grade_level}) What is 1/2 + 1/2?",
                    "options": ["1", "2", "1/4", "0"],
                    "answer": "1",
                }
            ]

        prompt = f"""
Create {count} CBSE Class {grade_level} level multiple-choice math quiz questions on topic: {topic}.
Return strict JSON array format only.
Each item must have keys: question, options (4 choices), answer.
""".strip()

        try:
            response = self._generate_content_with_fallback(prompt)
            raw_text = response.text if response and response.text else "[]"

            cleaned_text = raw_text.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned_text)
        except json.JSONDecodeError:
            return [
                {
                    "question": f"Could not parse AI quiz for topic {topic}. Try again.",
                    "options": ["OK", "Retry", "Later", "Skip"],
                    "answer": "Retry",
                }
            ]
        except Exception:
            return [
                {
                    "question": f"Gemini is unavailable right now for topic: {topic}",
                    "options": ["Try again", "Check API key", "Use sample quiz", "Skip"],
                    "answer": "Try again",
                }
            ]

    def generate_progress_feedback(self, topic_performance: List[dict]) -> str:
        """Create short child-friendly strengths and improvement feedback."""
        if not topic_performance:
            return "Great start! Take your first quiz to see personalized progress feedback."

        sorted_topics = sorted(topic_performance, key=lambda item: item.get("percentage", 0), reverse=True)
        strong_topic = sorted_topics[0]
        weak_topic = sorted_topics[-1]

        if strong_topic["topic"] == weak_topic["topic"]:
            return (
                f"You are doing well in {strong_topic['topic']}. "
                "Keep practicing to become even stronger."
            )

        return (
            f"You are strong in {strong_topic['topic']} and improving nicely. "
            f"Practice a little more in {weak_topic['topic']} to boost your score."
        )

    def generate_quiz_feedback(
        self,
        topic: str,
        score: int,
        total: int,
        topic_performance: List[dict],
    ) -> str:
        """Create feedback for a single quiz attempt focused on the same topic."""
        if total <= 0:
            return f"You completed a {topic} quiz. Try one more to get detailed feedback."

        accuracy = round((score / total) * 100, 2)
        current_topic = next(
            (item for item in topic_performance if item.get("topic", "").lower() == topic.lower()),
            None,
        )

        if accuracy >= 80:
            message = f"Great work in {topic}! Your quiz accuracy is {accuracy}%."
        elif accuracy >= 50:
            message = f"Nice effort in {topic}. Your quiz accuracy is {accuracy}%."
        else:
            message = f"Good attempt in {topic}. Your quiz accuracy is {accuracy}%."

        if current_topic:
            return f"{message} Keep practicing {topic} to push your topic average beyond {round(current_topic.get('percentage', 0), 2)}%."

        return f"{message} Practice a little more in {topic} to boost your score."
