import { z } from "zod";

import { ApiError, apiClient } from "../../lib/api-client";

const userSchema = z.object({
  id: z.string(),
  name: z.string(),
  email: z.string().email(),
  role: z.enum(["USER", "ADMIN"]),
  created_at: z.string(),
});

export const tokenResponseSchema = z.object({
  access_token: z.string().min(1),
  token_type: z.literal("bearer"),
  expires_in: z.number().positive(),
  user: userSchema,
});

export type LoginRequest = {
  email: string;
  password: string;
};

export type RegisterRequest = {
  name: string;
  email: string;
  password: string;
};

export function getApiFieldErrors(error: unknown): Record<string, string> {
  if (!(error instanceof ApiError) || error.code !== "VALIDATION_ERROR") {
    return {};
  }

  const payload = error.details as {
    error?: {
      details?: {
        fields?: Array<{ field?: unknown; message?: unknown }>;
      };
    };
  };
  const fields = payload.error?.details?.fields;

  if (!Array.isArray(fields)) {
    return {};
  }

  return fields.reduce<Record<string, string>>((errors, field) => {
    if (typeof field.field === "string" && typeof field.message === "string") {
      errors[field.field] = field.message;
    }
    return errors;
  }, {});
}

export async function login(request: LoginRequest) {
  const response = await apiClient.post<unknown>("/api/auth/login", request, {
    handleUnauthorized: false,
  });
  return tokenResponseSchema.parse(response);
}

export async function register(request: RegisterRequest) {
  const response = await apiClient.post<unknown>(
    "/api/auth/register",
    request,
    {
      handleUnauthorized: false,
    },
  );
  return userSchema.parse(response);
}
