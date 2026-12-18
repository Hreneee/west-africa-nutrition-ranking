const view = import.meta.env.VITE_TABLEAU_VIEW?.trim() ?? 'https://public.tableau.com/views/Nutrition-Library/Overview'
if (/^https:\/\/public\.tableau\.com\/views\/[\w.-]+\/[\w.-]+$/.test(view || '')) {
  import('./publication').then(({ mount }) => mount(view))
} else {
  import('./legacy')
}
