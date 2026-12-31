const form = document.querySelector('#search');
const input = document.querySelector('#zip');
const heading = document.querySelector('#heading');
const status = document.querySelector('#status');
const results = document.querySelector('#results');

function make(tag, className, content) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (content) element.textContent = content;
  return element;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const zip = input.value.trim();
  results.replaceChildren();
  status.textContent = 'Searching…';
  try {
    const response = await fetch(`/api/restaurants?zip=${encodeURIComponent(zip)}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Search failed.');
    heading.textContent = `Restaurants in ${zip}`;
    status.textContent = data.restaurants.length ? `${data.restaurants.length} place${data.restaurants.length === 1 ? '' : 's'} found` : 'No listings for this ZIP code yet. Try 32246, 32256, or 32204.';
    for (const place of data.restaurants) {
      const card = make('article', 'card');
      card.append(make('p', 'meta', `${place.kind} · ${place.neighborhood}`), make('h3', '', place.name));
      if (place.address) card.append(make('p', 'meta', place.address));
      if (place.review) card.append(make('p', 'meta', place.review.complete ? 'Food sections captured from menu source' : 'Partial menu review · more sections may be missing'));
      if (place.menu_url) {
        const fullMenu = make('a', 'source', 'View full restaurant menu');
        fullMenu.href = place.menu_url;
        fullMenu.target = '_blank';
        fullMenu.rel = 'noopener noreferrer';
        card.append(fullMenu);
      }
      const details = make('details');
      const confirmed = place.menu.filter(item => item.evidence.status === 'confirmed').length;
      const pending = place.menu.filter(item => item.evidence.status === 'needs_verification').length;
      const demo = place.menu.filter(item => item.evidence.status === 'demo').length;
      const parts = [];
      if (confirmed) parts.push(`${confirmed} confirmed`);
      if (pending) parts.push(`${pending} to verify`);
      if (demo) parts.push(`${demo} demo`);
      details.append(make('summary', '', `See menu items: ${parts.join(' · ')}`));
      const sections = new Map();
      for (const item of place.menu) {
        const sectionName = item.section || 'Menu items';
        if (!sections.has(sectionName)) sections.set(sectionName, make('ul'));
        const list = sections.get(sectionName);
        const row = make('li');
        row.append(make('strong', '', item.name + (item.vegan ? ' · Vegan' : '')), make('p', '', item.description));
        const evidence = item.evidence;
        row.append(make('small', 'meta', evidence.status === 'demo' ? 'Fictional demo item' : evidence.status === 'confirmed' ? `Restaurant-labelled vegetarian · checked ${evidence.checked_at}` : `Vegetarian status needs verification · checked ${evidence.checked_at}`));
        if (evidence.source_url) {
          const source = make('a', 'source', 'View source menu');
          source.href = evidence.source_url;
          source.target = '_blank';
          source.rel = 'noopener noreferrer';
          row.append(make('br'), source);
        }
        list.append(row);
      }
      for (const [sectionName, list] of sections) details.append(make('h4', '', sectionName), list);
      card.append(details);
      results.append(card);
    }
  } catch (error) {
    status.textContent = error.message;
  }
});
