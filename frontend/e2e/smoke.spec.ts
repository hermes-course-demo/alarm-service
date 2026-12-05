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

test('device detail filters alarms by severity', async ({ page }) => {
  const severityQueries: string[] = []
  page.on('request', (request) => {
    if (request.url().includes('/api/devices/1/alarms')) {
      severityQueries.push(new URL(request.url()).searchParams.get('severity') ?? '')
    }
  })

  await page.goto('/')
  await page.getByTestId('device-list').locator('a').first().click()

  const alarmRows = page.getByTestId('alarm-table').locator('tbody tr')
  await expect(alarmRows).toHaveCount(2)
  await page.getByLabel('篩選等級').selectOption('critical')
  await expect(alarmRows).toHaveCount(1)
  await expect(alarmRows.first()).toContainText('critical')
  await expect.poll(() => severityQueries).toContain('critical')

  await page.getByLabel('篩選等級').selectOption('')
  await expect(alarmRows).toHaveCount(2)
  await expect.poll(() => severityQueries.at(-1)).toBe('')
})
