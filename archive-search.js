const archiveSearch = document.querySelector('.archive-search');
if (archiveSearch) {
  const input = archiveSearch.querySelector('input[type="search"]');
  const addFilter = archiveSearch.querySelector('button[type="submit"]');
  const filterList = archiveSearch.querySelector('.archive-filters');
  const status = archiveSearch.querySelector('[role="status"]');
  const results = document.getElementById(input.getAttribute('aria-controls'));
  const activeFilters = new Map();

  function searchTerms(value) {
    const normalized = value.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
    return normalized.match(/[\p{L}\p{N}]+/gu) ?? [];
  }

  function draftFilter() {
    const label = input.value.trim();
    const terms = [...new Set(searchTerms(label))].sort();
    return { label, terms, key: terms.join(' ') };
  }

  const groups = Array.from(results.querySelectorAll('[data-search-list]'), (list) => ({
    section: list.closest('[data-search-group]'),
    items: Array.from(list.children, (entry) => ({ entry, words: searchTerms(entry.innerText) })),
  }));

  function filterEntries() {
    const draft = draftFilter();
    const terms = [...activeFilters.values()].flat().concat(draft.terms);
    addFilter.disabled = !draft.key || activeFilters.has(draft.key);
    filterList.hidden = activeFilters.size === 0;
    let total = 0;

    for (const { section, items } of groups) {
      let matches = 0;
      for (const { entry, words } of items) {
        entry.hidden = !terms.every((term) => words.some((word) => word.includes(term)));
        if (!entry.hidden) matches += 1;
      }
      if (section) section.hidden = matches === 0;
      total += matches;
    }

    if (!terms.length) status.textContent = '';
    else if (total === 0) status.textContent = 'No results found.';
    else status.textContent = total === 1 ? '1 result found.' : `${total} results found.`;
  }

  archiveSearch.addEventListener('submit', (event) => {
    event.preventDefault();
    const { label, terms, key } = draftFilter();
    if (!key || activeFilters.has(key)) return;

    activeFilters.set(key, terms);
    const item = document.createElement('li');
    const remove = document.createElement('button');
    const icon = document.createElement('span');
    remove.type = 'button';
    remove.setAttribute('aria-label', `Remove filter: ${label}`);
    remove.textContent = label;
    icon.textContent = '×';
    icon.setAttribute('aria-hidden', 'true');
    remove.append(icon);
    remove.addEventListener('click', () => {
      activeFilters.delete(key);
      item.remove();
      filterEntries();
      input.focus();
    });
    item.append(remove);
    filterList.append(item);
    input.value = '';
    filterEntries();
    input.focus();
  });

  archiveSearch.hidden = false;
  input.addEventListener('input', filterEntries);
  filterEntries();
}
