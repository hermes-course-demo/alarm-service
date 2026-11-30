import { defineConfig, devices } from '@playwright/test'

// E2E_BASE_URL points at a running stack (docker compose). Without it, the
// smoke test starts the Vite dev server and mocks the API.
const baseURL = process.env.E2E_BASE_URL ?? 'http://localhost:5173'

export default defineConfig({
  testDir: 'e2e',
  timeout: 30_000,
  use: { baseURL, viewport: { width: 1280, height: 800 } },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: process.env.E2E_BASE_URL
    ? undefined
    : { command: 'npm run dev -- --port 5173', url: baseURL, reuseExistingServer: true },
})
