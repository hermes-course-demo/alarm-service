import { test } from '@playwright/test'
import { mockApi } from './fixtures'

// Captures screenshots into e2e/screenshots/ for pull request descriptions.
// Usage: E2E_BASE_URL=http://localhost:5173 npm run screenshot
const DEVICE_ID = process.env.SCREENSHOT_DEVICE_ID ?? '1'

test.beforeEach(async ({ page }) => {
  if (!process.env.E2E_BASE_URL) await mockApi(page)
})

test('dashboard', async ({ page }) => {
  await page.goto('/')
  await page.getByTestId('timeline-chart').waitFor()
  await page.waitForLoadState('networkidle')
  await page.screenshot({ path: 'e2e/screenshots/dashboard.png', fullPage: true })
})

test('device detail', async ({ page }) => {
  await page.goto(`/devices/${DEVICE_ID}`)
  await page.getByTestId('device-info').waitFor()
  await page.waitForLoadState('networkidle')
  await page.screenshot({ path: 'e2e/screenshots/device-detail.png', fullPage: true })
})
