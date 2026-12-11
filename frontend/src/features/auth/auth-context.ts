import { createContext } from "react";

export type AuthSession = {
  user: {
    id: string;
    name: string;
    email: string;
    role: "USER" | "ADMIN";
  };
};

export type AuthContextValue = {
  session: AuthSession | null;
  isAuthenticated: boolean;
  establishSession: (
    session: AuthSession,
    token: string,
    expiresIn: number,
  ) => void;
  clearSession: () => void;
};

export const AuthContext = createContext<AuthContextValue | null>(null);
