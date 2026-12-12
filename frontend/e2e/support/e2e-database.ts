import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const E2E_DATABASE_NAME = "passora_e2e";

function readRootEnvFile(): Record<string, string> {
  try {
    const content = readFileSync(resolve(process.cwd(), "../.env"), "utf8");
    return Object.fromEntries(
      content
        .split(/\r?\n/)
        .map((line) => line.trim())
        .filter((line) => line && !line.startsWith("#") && line.includes("="))
        .map((line) => {
          const separator = line.indexOf("=");
          const key = line.slice(0, separator).trim();
          const value = line
            .slice(separator + 1)
            .trim()
            .replace(/^(['"])(.*)\1$/, "$2");
          return [key, value];
        }),
    );
  } catch {
    return {};
  }
}

function deriveE2eDatabaseUrl(): string {
  const envFile = readRootEnvFile();
  const raw =
    process.env.E2E_DATABASE_URL ??
    process.env.TEST_DATABASE_URL ??
    envFile.TEST_DATABASE_URL ??
    process.env.DATABASE_URL ??
    envFile.DATABASE_URL;
  if (!raw) {
    throw new Error(
      "E2E requires E2E_DATABASE_URL, TEST_DATABASE_URL or DATABASE_URL.",
    );
  }
  const match = raw.match(/^(.*\/)([^/?]+)(\?.*)?$/);
  if (!match) {
    throw new Error("Unable to derive the E2E database name from the URL.");
  }
  return `${match[1]}${E2E_DATABASE_NAME}${match[3] ?? ""}`;
}

export const E2E_DATABASE_URL = deriveE2eDatabaseUrl();
