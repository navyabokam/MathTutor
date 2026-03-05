import { Navigate } from "react-router-dom";
import { getStudent } from "../lib/auth";

function ProtectedRoute({ children }) {
  const student = getStudent();
  if (!student) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

export default ProtectedRoute;
