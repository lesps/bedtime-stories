import { expect, test, type Page } from '@playwright/test';

// The form factors the layout is held to (see README, "Responsive standards").
const SIZES = [
  { name: 'small phone', width: 320, height: 568 },
  { name: 'large phone', width: 430, height: 932 },
  { name: 'tablet portrait', width: 768, height: 1024 },
  { name: 'tablet landscape', width: 1024, height: 768 },
  { name: 'laptop', width: 1366, height: 768 },
  { name: 'wide desktop', width: 1920, height: 1080 },
];
const VIEWS = [
  '#/',
  '#/?by=cultures',
  '#/?by=themes',
  '#/tags/regions/east-asia',
  '#/tags/themes/tricksters',
  '#/s/aesop--the-fox-and-the-grapes',
  '#/surprise',
  '#/settings',
];

const pageWidth = (page: Page) =>
  page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);

for (const size of SIZES)
  test(`no sideways scrolling on the main views: ${size.name}`, async ({ page }) => {
    await page.setViewportSize(size);
    for (const view of VIEWS) {
      await page.goto(view);
      await page.locator('h1').first().waitFor();
      const [scroll, width] = await pageWidth(page);
      expect(scroll, view).toBeLessThanOrEqual(width!);
    }
  });

test('Browse by fits on one row on a 320px phone', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 568 });
  await page.goto('#/');
  await page.getByRole('radio', { name: 'Themes' }).waitFor();
  const tops = await page
    .getByRole('radiogroup', { name: 'Browse by' })
    .getByRole('radio')
    .evaluateAll((els) => els.map((e) => Math.round(e.getBoundingClientRect().top)));
  expect(new Set(tops).size).toBe(1);
});

test('a story’s tags are one sideways-scrolling row on a phone, wrapped on a tablet', async ({
  page,
}) => {
  const rows = () =>
    page
      .getByRole('list', { name: 'Tags' })
      .getByRole('link')
      .evaluateAll(
        (els) => new Set(els.map((e) => Math.round(e.getBoundingClientRect().top))).size,
      );
  await page.setViewportSize({ width: 320, height: 568 });
  await page.goto('#/s/aesop--the-fox-and-the-grapes');
  await page.getByRole('list', { name: 'Tags' }).waitFor();
  expect(await rows()).toBe(1);
  await page.setViewportSize({ width: 768, height: 1024 });
  expect(await rows()).toBeGreaterThan(1);
});

test('on a landscape screen the story starts on the first screen, under its picture', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto('#/s/aesop--the-fox-and-the-grapes');
  const first = page.locator('[data-block="1"]');
  await first.waitFor();
  expect((await first.boundingBox())!.y).toBeLessThan(768 - 40);
});

test('settings checkboxes keep their size when the label wraps', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 568 });
  await page.goto('#/settings');
  await page.getByRole('checkbox').first().waitFor();
  const boxes = await page
    .getByRole('checkbox')
    .evaluateAll((els) => els.map((e) => Math.round(e.getBoundingClientRect().width)));
  expect(boxes.length).toBeGreaterThan(2);
  expect(new Set(boxes).size).toBe(1);
});
