import { createContext } from "react";

export type AuthSession = {
  user: {
    id: string;
    fullName: string;
    email: string;
    role: "USER" | "ADMIN";
  };
};

export type AuthContextValue = {
  session: AuthSession | null;
  isAuthenticated: boolean;
  establishSession: (session: AuthSession, token: string) => void;
  clearSession: () => void;
};

export const AuthContext = createContext<AuthContextValue | null>(null);
