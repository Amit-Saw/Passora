import { defineConfig, devices } from "@playwright/test";

import { E2E_DATABASE_URL } from "./e2e/support/e2e-database";

const BACKEND_URL = "http://localhost:8100";
const FRONTEND_URL = "http://localhost:5180";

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
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command:
        "python -m uv run uvicorn app.main:app --host 127.0.0.1 --port 8100",
      cwd: "../backend",
      url: `${BACKEND_URL}/docs`,
      reuseExistingServer: false,
      timeout: 120_000,
      env: {
        ...process.env,
        APP_ENV: "development",
        DATABASE_URL: E2E_DATABASE_URL,
        TEST_DATABASE_URL: E2E_DATABASE_URL,
        CORS_ALLOWED_ORIGINS: JSON.stringify([FRONTEND_URL]),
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
