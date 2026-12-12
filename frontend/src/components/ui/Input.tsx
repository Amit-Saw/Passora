import { forwardRef, type InputHTMLAttributes } from "react";

type InputProps = InputHTMLAttributes<HTMLInputElement>;

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className = "", ...props }, ref) => (
    <input
      ref={ref}
      className={`min-h-12 w-full rounded-xl border border-input-border bg-input px-4 text-sm text-foreground outline-none transition-colors placeholder:text-muted-foreground focus:border-primary focus:ring-2 focus:ring-focus-ring/25 disabled:cursor-not-allowed disabled:bg-disabled disabled:text-disabled-foreground ${className}`}
      {...props}
    />
  ),
);

Input.displayName = "Input";
