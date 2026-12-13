import { fireEvent, screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { createStore } from '../storage/store';
import { renderApp } from '../test/renderApp';
import { versionsData } from '../test/versionsFixture';

describe('TagPage', () => {
  it('lists visible stories with the tag, alphabetically, with their collection', async () => {
    renderApp('/tags/themes/royalty');
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Kings, queens & castles' }),
    ).toBeInTheDocument();
    const list = screen.getByRole('list', { name: 'Kings, queens & castles' });
    expect(
      within(list)
        .getAllByRole('listitem')
        .map((li) => li.querySelector('.story-title')?.textContent),
    ).toEqual(['Rapunzel', 'Rapunzel (Hunt)', 'The Long One']);
    expect(list).toHaveTextContent("Grimms' Fairy Tales");
  });

  it('filters by length', async () => {
    renderApp('/tags/themes/royalty');
    const list = await screen.findByRole('list', { name: 'Kings, queens & castles' });
    // 15 min and up (stop index 6)
    fireEvent.change(screen.getByRole('slider', { name: 'Shortest' }), { target: { value: '6' } });
    expect(within(list).getAllByRole('listitem')).toHaveLength(1);
    expect(list).toHaveTextContent('The Long One');
    expect(screen.getByText('1 of 3 stories')).toBeInTheDocument();
  });

  it('links back to the library, browsing that kind of tag', async () => {
    renderApp('/tags/themes/royalty');
    expect(await screen.findByRole('link', { name: '‹ Themes' })).toHaveAttribute(
      'href',
      '/?by=themes',
    );
  });

  it('says the kind of tag it is', async () => {
    renderApp('/tags/cultures/greek');
    expect(await screen.findByText(/Culture/)).toBeInTheDocument();
  });

  it('lists the listed stories of a kind of story, linking back to the themes', async () => {
    renderApp('/tags/themes/love', createStore(localStorage), {}, versionsData);
    expect(await screen.findByRole('heading', { level: 1, name: 'Love stories' })).toBeVisible();
    // The mature original is hidden; its retelling is listed.
    expect(
      within(screen.getByRole('list', { name: 'Love stories' }))
        .getAllByRole('listitem')
        .map((li) => li.querySelector('.story-title')?.textContent),
    ).toEqual(['Deirdre and the Sons of Usna', 'Oisin in Tir na nOg']);
    expect(screen.getByRole('link', { name: '‹ Themes' })).toHaveAttribute('href', '/?by=themes');
  });

  it('sends old kind-of-story links to the theme that replaced them', async () => {
    renderApp('/tags/kinds/heroes-monsters', createStore(localStorage), {}, versionsData);
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Heroes and great deeds' }),
    ).toBeVisible();
  });

  it('shows not found for an unknown tag or kind', async () => {
    renderApp('/tags/themes/nope');
    expect(await screen.findByRole('heading', { name: 'Not found' })).toBeInTheDocument();
  });
});
