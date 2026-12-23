/* Homepage goals and free-planner search. Without this script the goal tiles
   still work as plain links to the matching section of /tools/. */
(() => {
  'use strict';
  const section = document.querySelector('.home-free');
  if (!section) return;
  const goals = section.querySelector('#home-goal-list');
  const tiles = [...section.querySelectorAll('[data-goal]')];
  const panels = [...section.querySelectorAll('.home-goal-panel')];
  const input = section.querySelector('input[type="search"]');
  const results = section.querySelector('.planner-search-results');
  const status = results.querySelector('.planner-result-count');
  const grid = results.querySelector('.home-free-grid');
  const LIMIT = 12;

  const openGoal = id => {
    panels.forEach(panel => { panel.hidden = panel.id !== 'goal-' + id; });
    tiles.forEach(tile => {
      if (tile.dataset.goal === id) tile.setAttribute('aria-current', 'true');
      else tile.removeAttribute('aria-current');
    });
  };
  tiles.forEach(tile => tile.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    openGoal(tile.dataset.goal);
    // On small screens the planners can open below the visible area.
    const panel = section.querySelector('#goal-' + tile.dataset.goal);
    if (panel.getBoundingClientRect().top > window.innerHeight * 0.6) {
      const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      panel.scrollIntoView({behavior: calm ? 'auto' : 'smooth', block: 'start'});
    }
  }));

  let planners = null, loading = null;
  const load = () => {
    if (!loading) {
      loading = fetch('/assets/home-planners.json')
        .then(response => { if (!response.ok) throw new Error('Planner list unavailable'); return response.json(); })
        .then(list => { planners = list; })
        .catch(() => { loading = null; });
    }
    return loading;
  };
  const normalize = value => String(value).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const has = (text, word) => text.includes(word) || (word.length > 3 && word.endsWith('s') && text.includes(word.slice(0, -1)));
  const find = (list, words, titleOf, textOf) => list
    .filter(item => { const text = normalize(titleOf(item) + ' ' + textOf(item)); return words.every(word => has(text, word)); })
    .map(item => ({item, inTitle: words.every(word => has(normalize(titleOf(item)), word))}))
    .sort((a, b) => b.inTitle - a.inTitle)
    .map(match => match.item);
  const card = (url, title, text, image, label, free) => {
    const link = document.createElement('a');
    link.className = 'home-free-card';
    link.href = url;
    const preview = document.createElement('div');
    preview.className = 'planner-preview';
    const img = document.createElement('img');
    img.src = image; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async';
    preview.append(img);
    if (free) {
      const badge = document.createElement('span');
      badge.className = 'planner-free-badge'; badge.textContent = 'FREE';
      preview.append(badge);
    }
    const body = document.createElement('div');
    body.className = 'planner-card-body';
    const heading = document.createElement('h3'), summary = document.createElement('p'), open = document.createElement('span');
    heading.textContent = title; summary.textContent = text;
    open.className = 'planner-open'; open.textContent = label + ' ';
    const arrow = document.createElement('span');
    arrow.setAttribute('aria-hidden', 'true'); arrow.textContent = '↗';
    open.append(arrow);
    body.append(heading, summary, open);
    link.append(preview, body);
    return link;
  };
  const render = () => {
    const words = normalize(input.value).split(' ').filter(Boolean);
    results.hidden = words.length === 0;
    goals.hidden = words.length !== 0;
    if (!words.length) { grid.replaceChildren(); status.textContent = ''; return; }
    if (!planners) {
      status.textContent = 'Searching…';
      load().then(() => { if (planners) render(); else status.textContent = 'Search is not available right now. Browse all free planners below.'; });
      return;
    }
    const found = find(planners, words, item => item.title, item => item.text + ' ' + item.words);
    if (found.length) {
      grid.replaceChildren(...found.slice(0, LIMIT).map(item => card(item.url, item.title, item.text, item.img, 'Open planner', true)));
      status.textContent = found.length > LIMIT ? `Showing ${LIMIT} of ${found.length} matching planners` : `${found.length} matching planner${found.length === 1 ? '' : 's'}`;
      return;
    }
    // Nothing free matches: offer Journal articles on the subject instead.
    const articles = find(window.posts || [], words, item => item.title, item => item.excerpt || '').slice(0, 4);
    grid.replaceChildren(...articles.map(item => card(item.url, item.title, item.excerpt || '', item.img, 'Read guide', false)));
    status.textContent = articles.length ? 'No free planner matches, but these guides may help' : 'No matching planners. Try a shorter or different word.';
  };
  input.addEventListener('focus', load, {once: true});
  input.addEventListener('input', render);
  results.querySelector('.planner-reset').addEventListener('click', () => { input.value = ''; render(); input.focus(); });
})();
