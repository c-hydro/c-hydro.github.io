const menu = document.querySelector('#menu');
const navigation = document.querySelector('#navigation');
const mobile = matchMedia('(max-width: 920px)');
function setMenu(open) {
  navigation.hidden = !open;
  menu.setAttribute('aria-expanded', String(open));
}
function layout() {
  menu.hidden = !mobile.matches;
  setMenu(!mobile.matches);
}
layout();
mobile.addEventListener('change', layout);
menu.addEventListener('click', () => setMenu(navigation.hidden));

const filters = document.querySelector('.filters');
if (filters) {
  filters.hidden = false;
  const query = filters.querySelector('input[type=search]');
  const language = filters.querySelector('select');
  const docs = filters.querySelector('input[type=checkbox]');
  const result = document.querySelector('#result');
  const clear = document.querySelector('#clear');
  const sections = document.querySelectorAll('[data-area]');
  function filter() {
    const words = query.value.toLowerCase().trim().split(/\s+/);
    let total = 0;
    for (const section of sections) {
      let count = 0;
      for (const card of section.querySelectorAll('[data-card]')) {
        const text = (card.id + ' ' + card.querySelector('h3').textContent + ' ' +
          card.querySelector('p').textContent + ' ' + card.dataset.language + ' ' +
          section.querySelector('h2 a').textContent).toLowerCase();
        card.hidden = !words.every(word => text.includes(word)) ||
          (language.value && language.value !== card.dataset.language) ||
          (docs.checked && card.dataset.docs !== '1');
        if (!card.hidden) count++;
      }
      section.hidden = !count;
      section.querySelector('h2 span').textContent = count;
      total += count;
    }
    clear.hidden = !(query.value || language.value || docs.checked);
    result.textContent = clear.hidden ? '' : total ? total + (total === 1 ? ' package' : ' packages') : 'No matching packages.';
  }
  filters.addEventListener('input', filter);
  function reset() {
    query.value = language.value = '';
    docs.checked = false;
    filter();
  }
  clear.addEventListener('click', () => { reset(); query.focus(); });
  function reveal() {
    const target = document.getElementById(location.hash.slice(1));
    if (target && target.hidden) {
      reset();
      target.scrollIntoView();
    }
  }
  window.addEventListener('hashchange', reveal);
  filter();
  reveal();
}
