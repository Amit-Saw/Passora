import { Navigate, Outlet } from "react-router-dom";

import { useAuth } from "../../features/auth/useAuth";

export function AdminRoute() {
  const { session } = useAuth();

  if (!session) {
    return <Navigate to="/login" replace />;
  }

  if (session.user.role !== "ADMIN") {
    return <Navigate to="/403" replace />;
  }

  return <Outlet />;
}
