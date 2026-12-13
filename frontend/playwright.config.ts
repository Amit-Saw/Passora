import { defineConfig, devices } from "@playwright/test";

import { E2E_DATABASE_URL } from "./e2e/support/e2e-database";

const BACKEND_URL = "http://localhost:8100";
const FRONTEND_URL = "http://localhost:5180";
const UV_COMMAND = process.env.E2E_UV_COMMAND ?? "python -m uv";

export default defineConfig({
  testDir: "./e2e",
  globalSetup: "./e2e/global-setup.ts",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 60_000,
  expect: { timeout: 10_000 },
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: FRONTEND_URL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "off",
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit", use: { ...devices["Desktop Safari"] } },
  ],
  webServer: [
    {
      command: `${UV_COMMAND} run uvicorn app.main:app --host 127.0.0.1 --port 8100`,
      cwd: "../backend",
      url: `${BACKEND_URL}/docs`,
      reuseExistingServer: false,
      timeout: 120_000,
      env: {
        ...process.env,
        APP_ENV: "development",
        DATABASE_URL: E2E_DATABASE_URL,
        CORS_ALLOWED_ORIGINS: JSON.stringify([FRONTEND_URL]),
        // Rate limiting and JSON logging are covered by backend tests; the
        // E2E suite's repeated logins would otherwise exhaust the auth limits.
        RATE_LIMIT_ENABLED: "false",
        STRUCTURED_LOGGING: "false",
      },
    },
    {
      command: "npm run dev -- --port 5180 --strictPort",
      url: FRONTEND_URL,
      reuseExistingServer: false,
      timeout: 120_000,
      env: {
        ...process.env,
        VITE_API_BASE_URL: BACKEND_URL,
      },
    },
  ],
});
