const AUTH_KEY = "math_tutor_student";

export function saveStudent(student) {
  localStorage.setItem(AUTH_KEY, JSON.stringify(student));
}

export function getStudent() {
  const raw = localStorage.getItem(AUTH_KEY);
  if (!raw) return null;

  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function clearStudent() {
  localStorage.removeItem(AUTH_KEY);
}
