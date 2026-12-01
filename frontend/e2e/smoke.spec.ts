import { expect, test } from '@playwright/test'
import { mockApi } from './fixtures'

test.beforeEach(async ({ page }) => {
  if (!process.env.E2E_BASE_URL) await mockApi(page)
})

test('dashboard shows devices and the alarm timeline', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByTestId('device-list').locator('li').first()).toBeVisible()
  await expect(page.getByTestId('timeline-chart')).toBeVisible()
})

test('device detail shows device info and alarms', async ({ page }) => {
  await page.goto('/')
  await page.getByTestId('device-list').locator('a').first().click()
  await expect(page.getByTestId('device-info')).toBeVisible()
  await expect(page.getByTestId('alarm-stats-card')).toBeVisible()
  await expect(page.getByTestId('alarm-table')).toBeVisible()
})
