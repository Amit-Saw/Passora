import { execFileSync } from "node:child_process";
import { resolve } from "node:path";

export default function globalSetup(): void {
  const backendDirectory = resolve(process.cwd(), "../backend");
  execFileSync(
    "python",
    ["-m", "uv", "run", "python", "tests/e2e/prepare_database.py"],
    {
      cwd: backendDirectory,
      stdio: "inherit",
      env: { ...process.env },
    },
  );
}
