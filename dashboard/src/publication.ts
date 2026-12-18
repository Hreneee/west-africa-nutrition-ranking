import './publication.css'

export function mount(view: string) {
  const root = document.querySelector('#root')!
  root.innerHTML = `
    <header><span>West Africa nutrition research</span>
      <a href="https://github.com/Hreneee/west-africa-nutrition-ranking">GitHub repository ↗</a></header>
    <main>
      <section class="intro">
        <h1>Food priorities in West Africa</h1>
        <p>Explore how research on nutrient deficiencies informs the ranking of foods in West Africa.</p>
      </section>
      <div class="tools"><nav aria-label="Dashboard pages"></nav>
        <a class="direct">Open in Tableau Public ↗</a></div>
      <p class="compact">Scroll across the workbook or open it in Tableau Public for more space.</p>
      <div id="status" role="status">Loading the Tableau workbook…</div>
      <div id="frame" tabindex="0" role="region" aria-label="Tableau nutrition analysis"></div>
    </main>
    <footer>Adapted from Vincent et al., <a href="https://doi.org/10.4060/ca7779b">FAO/INFOODS Food Composition Table for Western Africa (2019)</a>. © FAO 2020.
    <a href="https://creativecommons.org/licenses/by-nc-sa/3.0/igo/">CC BY-NC-SA 3.0 IGO</a>. Independent analysis. No FAO endorsement implied.</footer>`
  root.querySelector<HTMLAnchorElement>('.direct')!.href = view
  const frame = document.querySelector<HTMLElement>('#frame')!
  const status = document.querySelector<HTMLElement>('#status')!
  const pages = ['Overview', 'Food explorer', 'Literature', 'Sensitivity']
  const nav = root.querySelector('nav')!
  const direct = root.querySelector<HTMLAnchorElement>('.direct')!
  const viz = document.createElement('tableau-viz') as HTMLElement & {
    workbook: { activateSheetAsync(name: string): Promise<unknown> }
  }
  const buttons = pages.map(name => {
    const button = document.createElement('button')
    button.textContent = name
    button.disabled = true
    button.setAttribute('aria-pressed', String(name === pages[0]))
    button.onclick = async () => {
      if (button.getAttribute('aria-pressed') === 'true') return
      buttons.forEach(b => b.disabled = true)
      const url = new URL(name.replace(/ /g, ''), view).href
      try {
        await viz.workbook.activateSheetAsync(name)
      } catch {
        viz.setAttribute('src', url)
      } finally {
        direct.href = url
        buttons.forEach(b => {
          b.disabled = false
          b.setAttribute('aria-pressed', String(b === button))
        })
      }
    }
    nav.append(button)
    return button
  })
  const fallback = () => {
    status.hidden = false
    frame.hidden = true
    status.textContent = 'The embedded workbook is unavailable. '
    const link = document.createElement('a')
    link.href = direct.href
    link.textContent = 'View it directly on Tableau Public ↗'
    status.append(link)
  }
  const timeout = window.setTimeout(fallback, 30000)
  viz.addEventListener('firstinteractive', () => {
    clearTimeout(timeout)
    buttons.forEach(b => b.disabled = false)
    status.hidden = true
    frame.hidden = false
  })
  viz.addEventListener('vizloaderror', fallback)
  viz.setAttribute('hide-tabs', '')
  viz.setAttribute('src', view)
  viz.setAttribute('toolbar', 'bottom')
  viz.setAttribute('width', '1104')
  viz.setAttribute('height', '996')
  frame.append(viz)
  const script = document.createElement('script')
  script.type = 'module'
  script.src = 'https://public.tableau.com/javascripts/api/tableau.embedding.3.latest.min.js'
  script.onerror = fallback
  document.head.append(script)
}
