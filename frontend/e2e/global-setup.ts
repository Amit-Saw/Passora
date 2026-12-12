import { execFileSync } from "node:child_process";
import { resolve } from "node:path";

export default function globalSetup(): void {
  const backendDirectory = resolve(process.cwd(), "../backend");
  const uvCommand = process.env.E2E_UV_COMMAND ?? "python -m uv";
  const [command, ...prefix] = uvCommand.split(/\s+/);
  execFileSync(
    command,
    [...prefix, "run", "python", "tests/e2e/prepare_database.py"],
    {
      cwd: backendDirectory,
      stdio: "inherit",
      env: { ...process.env },
    },
  );
}
