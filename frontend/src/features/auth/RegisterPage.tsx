import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";

import { Button } from "../../components/ui/Button";
import { Container } from "../../components/ui/Container";
import { FormField } from "../../components/ui/FormField";
import { Input } from "../../components/ui/Input";
import { PasswordInput } from "../../components/ui/PasswordInput";
import { ApiError } from "../../lib/api-client";
import {
  getApiFieldErrors,
  register as registerAccount,
} from "./auth-api";

const registerSchema = z
  .object({
    name: z.string().trim().min(1, "Full name is required").max(100),
    email: z
      .string()
      .trim()
      .min(1, "Email is required")
      .email("Enter a valid email"),
    password: z
      .string()
      .min(15, "Password must be at least 15 characters")
      .max(128, "Password must be 128 characters or fewer"),
    confirmPassword: z.string(),
  })
  .refine((values) => values.password === values.confirmPassword, {
    path: ["confirmPassword"],
    message: "Passwords do not match",
  });

type RegisterValues = z.infer<typeof registerSchema>;

export function RegisterPage() {
  const navigate = useNavigate();
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      name: "",
      email: "",
      password: "",
      confirmPassword: "",
    },
  });
  const mutation = useMutation({
    mutationFn: registerAccount,
    onSuccess() {
      navigate("/login", {
        replace: true,
        state: { registrationSuccess: true },
      });
    },
    onError(error) {
      const fieldErrors = getApiFieldErrors(error);
      if (fieldErrors.name) {
        setError("name", { message: fieldErrors.name });
      }
      if (fieldErrors.email) {
        setError("email", { message: fieldErrors.email });
      }
      if (fieldErrors.password) {
        setError("password", { message: fieldErrors.password });
      }
      if (fieldErrors.name || fieldErrors.email || fieldErrors.password) {
        return;
      }

      if (
        error instanceof ApiError &&
        error.status === 409 &&
        error.code === "EMAIL_ALREADY_EXISTS"
      ) {
        setError("email", {
          message: "An account already uses this email",
        });
        return;
      }
      setError("root", {
        message: "Unable to create your account. Try again.",
      });
    },
  });

  return (
    <Container>
      <div className="mx-auto max-w-md py-12 sm:py-20">
        <h1 className="text-3xl font-semibold">Create your account</h1>
        <p className="mt-3 text-muted-foreground">
          Register to discover events and reserve tickets.
        </p>
        <form
          className="mt-8 space-y-5"
          onSubmit={handleSubmit(({ name, email, password }) =>
            mutation.mutate({ name, email, password }),
          )}
          noValidate
        >
          <FormField
            label="Full name"
            htmlFor="register-name"
            error={errors.name?.message}
          >
            <Input
              id="register-name"
              autoComplete="name"
              {...register("name")}
            />
          </FormField>
          <FormField
            label="Email address"
            htmlFor="register-email"
            error={errors.email?.message}
          >
            <Input
              id="register-email"
              type="email"
              autoComplete="email"
              {...register("email")}
            />
          </FormField>
          <FormField
            label="Password"
            htmlFor="register-password"
            error={errors.password?.message}
            hint="Use 15–128 characters."
          >
            <PasswordInput
              id="register-password"
              autoComplete="new-password"
              {...register("password")}
            />
          </FormField>
          <FormField
            label="Confirm password"
            htmlFor="register-confirm-password"
            error={errors.confirmPassword?.message}
          >
            <PasswordInput
              id="register-confirm-password"
              autoComplete="new-password"
              {...register("confirmPassword")}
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
            {mutation.isPending ? "Creating account…" : "Create account"}
          </Button>
        </form>
        <p className="mt-6 text-center text-sm text-muted-foreground">
          Already have an account?{" "}
          <Link className="font-semibold text-primary" to="/login">
            Log in
          </Link>
        </p>
      </div>
    </Container>
  );
}
