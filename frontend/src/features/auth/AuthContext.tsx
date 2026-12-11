import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type PropsWithChildren,
} from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { setAccessToken, setUnauthorizedHandler } from "../../lib/api-client";
import { queryClient } from "../../lib/query-client";
import {
  AuthContext,
  type AuthContextValue,
  type AuthSession,
} from "./auth-context";

export function AuthProvider({ children }: PropsWithChildren) {
  const [session, setSession] = useState<AuthSession | null>(null);
  const [expiresAt, setExpiresAt] = useState<number | null>(null);
  const navigate = useNavigate();
  const location = useLocation();

  const clearSession = useCallback(() => {
    setAccessToken(null);
    setSession(null);
    setExpiresAt(null);
    queryClient.clear();
  }, []);

  const redirectToLogin = useCallback(() => {
    const destination =
      location.pathname === "/login" || location.pathname === "/register"
        ? "/"
        : location.pathname;
    navigate(`/login?from=${encodeURIComponent(destination)}`, {
      replace: true,
    });
  }, [location.pathname, navigate]);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      clearSession();
      redirectToLogin();
    });

    return () => setUnauthorizedHandler(null);
  }, [clearSession, redirectToLogin]);

  useEffect(() => {
    if (expiresAt === null) {
      return;
    }

    const timeout = window.setTimeout(
      () => {
        clearSession();
        redirectToLogin();
      },
      Math.max(0, expiresAt - Date.now()),
    );

    return () => window.clearTimeout(timeout);
  }, [clearSession, expiresAt, redirectToLogin]);

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      isAuthenticated: session !== null,
      establishSession(nextSession, token, expiresIn) {
        setAccessToken(token);
        setSession(nextSession);
        setExpiresAt(Date.now() + expiresIn * 1000);
      },
      clearSession,
    }),
    [clearSession, session],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
