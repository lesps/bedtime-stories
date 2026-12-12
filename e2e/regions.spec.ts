import { expect, test } from '@playwright/test';

test('a region opens from the Cultures view, and its people sections link to stories', async ({
  page,
}) => {
  await page.goto('#/?by=cultures');
  await page
    .getByRole('heading', { level: 3, name: 'Pacific and Australia' })
    .getByRole('link')
    .click();
  await expect(
    page.getByRole('heading', { level: 1, name: 'Pacific and Australia' }),
  ).toBeVisible();

  // One section per people, each heading linking to that culture's page.
  const maori = page.getByRole('heading', { level: 2, name: 'Māori' });
  await expect(maori).toBeVisible();
  await expect(page.getByRole('heading', { level: 2, name: 'Hawaiian' })).toBeVisible();
  await expect(maori.getByRole('link')).toHaveAttribute('href', '#/tags/cultures/maori');

  const list = page.getByRole('list', { name: 'Māori' });
  const first = list.getByRole('listitem').first();
  const title = (await first.locator('.story-title').textContent())!.trim();
  await first.locator('a.story-link').click();
  await expect(page.getByRole('heading', { level: 1, name: title })).toBeVisible();
  await expect(page).toHaveURL(/#\/s\//);
});
