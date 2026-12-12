import { fireEvent, screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { createStore } from '../storage/store';
import { regionsData } from '../test/regionsFixture';
import { renderApp } from '../test/renderApp';

const open = (path: string) => renderApp(path, createStore(localStorage), {}, regionsData);
const titles = (list: HTMLElement) =>
  within(list)
    .getAllByRole('listitem')
    .map((li) => li.querySelector('.story-title')?.textContent);

describe('RegionPage', () => {
  it('lists each people of the region under its own heading, the largest first', async () => {
    open('/tags/regions/greece-rome');
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Greece and Rome' }),
    ).toBeInTheDocument();
    expect(screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent)).toEqual([
      'Ancient Greek',
      'Ancient Roman',
    ]);
    expect(screen.getByRole('link', { name: 'Ancient Greek' })).toHaveAttribute(
      'href',
      '/tags/cultures/greek',
    );
  });

  it('lists myths before fairy tales and fables, leaving out hidden stories', async () => {
    open('/tags/regions/greece-rome');
    const greek = await screen.findByRole('list', { name: 'Ancient Greek' });
    expect(titles(greek)).toEqual(['Arachne', 'Perseus', 'A Fable of the Ant']);
    expect(titles(screen.getByRole('list', { name: 'Ancient Roman' }))).toEqual([
      'Romulus and Remus',
    ]);
    expect(screen.getByText('4 stories')).toBeInTheDocument();
  });

  it('filters every section by length', async () => {
    open('/tags/regions/greece-rome');
    await screen.findByRole('list', { name: 'Ancient Greek' });
    fireEvent.change(screen.getByRole('slider', { name: 'Shortest' }), { target: { value: '6' } });
    expect(screen.getByText('0 of 4 stories')).toBeInTheDocument();
    expect(screen.queryByRole('list', { name: 'Ancient Greek' })).not.toBeInTheDocument();
  });

  it('links back to the cultures view', async () => {
    open('/tags/regions/greece-rome');
    expect(await screen.findByRole('link', { name: '‹ Cultures' })).toHaveAttribute(
      'href',
      '/?by=cultures',
    );
  });

  it('shows not found for an unknown region', async () => {
    open('/tags/regions/atlantis');
    expect(await screen.findByRole('heading', { name: 'Not found' })).toBeInTheDocument();
  });
});
