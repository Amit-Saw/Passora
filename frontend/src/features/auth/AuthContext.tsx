import { useMemo, useState, type PropsWithChildren } from "react";

import { setAccessToken } from "../../lib/api-client";
import {
  AuthContext,
  type AuthContextValue,
  type AuthSession,
} from "./auth-context";

export function AuthProvider({ children }: PropsWithChildren) {
  const [session, setSession] = useState<AuthSession | null>(null);

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      isAuthenticated: session !== null,
      establishSession(nextSession, token) {
        setAccessToken(token);
        setSession(nextSession);
      },
      clearSession() {
        setAccessToken(null);
        setSession(null);
      },
    }),
    [session],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
