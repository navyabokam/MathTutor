import re
from typing import Dict, List

from sympy import Eq, Symbol, sympify
from sympy.core.sympify import SympifyError
from sympy.solvers import solve


class MathSolverService:
    """Provides step-by-step solving for beginner-friendly school math questions."""

    linear_pattern = re.compile(r"^\s*([+-]?\d*)x\s*([+-]\s*\d+)?\s*=\s*([+-]?\d+)\s*$")

    def solve_with_steps(self, question: str) -> Dict[str, List[str]]:
        """
        Solve an equation and return readable steps.

        Currently includes clear steps for equations like: 2x + 5 = 15.
        Falls back to SymPy solve() for other forms.
        """
        normalized = question.lower().replace("solve", "").strip()
        normalized = normalized.replace(" ", "")

        if "=" in normalized:
            steps = self._solve_equation_with_steps(normalized)
            return {"steps": steps}

        # Expression simplification fallback.
        try:
            expression = sympify(normalized)
            return {
                "steps": [
                    f"Step 1: Start with the expression: {normalized}",
                    f"Step 2: Simplify the expression.",
                    f"Final Answer: {expression.simplify()}",
                ]
            }
        except SympifyError:
            return {
                "steps": [
                    "I could not solve this yet. Please try a simple equation like: 2x + 5 = 15"
                ]
            }

    def _solve_equation_with_steps(self, equation_text: str) -> List[str]:
        """Generate school-level steps for linear equations, then fallback to generic solve."""
        linear_match = self.linear_pattern.match(equation_text)
        if linear_match:
            return self._solve_linear_equation_steps(equation_text)

        try:
            left_side, right_side = equation_text.split("=")
            symbol = Symbol("x")
            equation = Eq(sympify(left_side), sympify(right_side))
            answers = solve(equation, symbol)
            return [
                f"Step 1: Start with the equation: {left_side} = {right_side}",
                "Step 2: Use algebraic operations to isolate x.",
                f"Final Answer: x = {answers[0] if answers else 'No real solution found'}",
            ]
        except (SympifyError, ValueError, IndexError):
            return ["I couldn't parse this equation. Please try again with a clearer format."]

    def _solve_linear_equation_steps(self, equation_text: str) -> List[str]:
        """Create explicit step-by-step output for ax + b = c."""
        left_side, right_side = equation_text.split("=")

        # Parse forms like x+5=15, 2x-3=9, -4x+8=0
        coefficient_match = re.match(r"^([+-]?\d*)x([+-]\d+)?$", left_side)
        if not coefficient_match:
            return ["I couldn't parse this linear equation. Try something like 2x+5=15."]

        raw_a = coefficient_match.group(1)
        raw_b = coefficient_match.group(2)

        if raw_a in ("", "+"):
            a = 1
        elif raw_a == "-":
            a = -1
        else:
            a = int(raw_a)

        b = int(raw_b) if raw_b else 0
        c = int(right_side)

        steps = [f"Step 1: {a}x {'+' if b >= 0 else '-'} {abs(b)} = {c}"] if b != 0 else [f"Step 1: {a}x = {c}"]

        if b != 0:
            after_subtract = c - b
            operation_text = f"Subtract {b}" if b > 0 else f"Add {abs(b)}"
            steps.append(f"Step 2: {operation_text} from both sides")
            steps.append(f"{a}x = {after_subtract}")
            c = after_subtract

        if a != 1:
            steps.append(f"Step {len(steps) + 1}: Divide both sides by {a}")
        result = c / a
        steps.append(f"x = {int(result) if result.is_integer() else result}")

        return steps
