import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { z } from "zod";

import { Button } from "../../components/ui/Button";
import { FormField } from "../../components/ui/FormField";
import { Input } from "../../components/ui/Input";
import { PasswordInput } from "../../components/ui/PasswordInput";
import { Container } from "../../components/ui/Container";
import { ApiError } from "../../lib/api-client";
import { useAuth } from "./useAuth";
import { getApiFieldErrors, login } from "./auth-api";

const loginSchema = z.object({
  email: z
    .string()
    .trim()
    .min(1, "Email is required")
    .email("Enter a valid email"),
  password: z.string().min(1, "Password is required"),
});

type LoginValues = z.infer<typeof loginSchema>;

function safeDestination(value: string | null): string | null {
  if (!value || !value.startsWith("/") || value.startsWith("//")) {
    return null;
  }
  return value;
}

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { establishSession } = useAuth();
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });
  const mutation = useMutation({
    mutationFn: login,
    onSuccess(result) {
      establishSession(
        { user: result.user },
        result.access_token,
        result.expires_in,
      );
      const requested = safeDestination(
        new URLSearchParams(location.search).get("from"),
      );
      navigate(
        requested ??
          (result.user.role === "ADMIN" ? "/admin/events" : "/events"),
        { replace: true },
      );
    },
    onError(error) {
      const fieldErrors = getApiFieldErrors(error);
      if (fieldErrors.email) {
        setError("email", { message: fieldErrors.email });
      }
      if (fieldErrors.password) {
        setError("password", { message: fieldErrors.password });
      }
      if (fieldErrors.email || fieldErrors.password) {
        return;
      }

      const message =
        error instanceof ApiError && error.status === 401
          ? "Invalid email or password"
          : "Unable to log in. Try again.";
      setError("root", { message });
    },
  });

  return (
    <Container>
      <div className="mx-auto max-w-md py-12 sm:py-20">
        <h1 className="text-3xl font-semibold">Log in to Passora</h1>
        <p className="mt-3 text-muted-foreground">
          Continue to your events and bookings.
        </p>
        {location.state &&
        typeof location.state === "object" &&
        "registrationSuccess" in location.state ? (
          <p
            className="mt-6 rounded-lg bg-success-subtle p-4 text-sm text-success"
            role="status"
          >
            Account created. Log in to continue.
          </p>
        ) : null}
        <form
          className="mt-8 space-y-5"
          onSubmit={handleSubmit((values) => mutation.mutate(values))}
          noValidate
        >
          <FormField
            label="Email address"
            htmlFor="login-email"
            error={errors.email?.message}
          >
            <Input
              id="login-email"
              type="email"
              autoComplete="email"
              {...register("email")}
            />
          </FormField>
          <FormField
            label="Password"
            htmlFor="login-password"
            error={errors.password?.message}
          >
            <PasswordInput
              id="login-password"
              autoComplete="current-password"
              {...register("password")}
            />
          </FormField>
          {errors.root ? (
            <p
              className="rounded-lg bg-danger-subtle p-4 text-sm text-danger"
              role="alert"
            >
              {errors.root.message}
            </p>
          ) : null}
          <Button
            type="submit"
            className="w-full"
            disabled={mutation.isPending}
          >
            {mutation.isPending ? "Logging in…" : "Log in"}
          </Button>
        </form>
        <p className="mt-6 text-center text-sm text-muted-foreground">
          New to Passora?{" "}
          <Link className="font-semibold text-primary" to="/register">
            Create an account
          </Link>
        </p>
      </div>
    </Container>
  );
}
