(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const coin = cents => `${Math.floor(cents / 100).toLocaleString('en-US')}.${String(cents % 100).padStart(2, '0')}`;
  function node(tag, text = '', className = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    if (className) element.className = className;
    return element;
  }
  const focus = element => element?.focus({preventScroll: true});
  document.addEventListener('click', event => {
    const button = event.target.closest('button[data-step]');
    if (!button) return;
    const input = button.parentElement.querySelector('input');
    const current = Number.isFinite(input.valueAsNumber) ? Math.trunc(input.valueAsNumber) : 0;
    input.value = Math.max(Number(input.min), Math.min(Number(input.max), current + Number(button.dataset.step)));
    input.dispatchEvent(new Event('input', {bubbles: true}));
  });
  document.addEventListener('input', event => {
    if (event.target.form?.id === 'order-form' && byId('quote').firstElementChild) {
      byId('quote').replaceChildren();
      const notice = byId('station-notice');
      notice.textContent = 'Batch changed. Check it again before brewing.';
      notice.className = 'notice';
      notice.hidden = false;
    }
  });
//lines 30th to 54 are for scroll-direction sticky
  const header = document.querySelector('.top');
  let lastScrollY = window.scrollY;

  window.addEventListener('scroll', () => {
    const currentScrollY = Math.max(0, window.scrollY);
    const difference = currentScrollY - lastScrollY;

    if (currentScrollY <= 72) {
      header.classList.remove('is-hidden');
      lastScrollY = currentScrollY;
      return;
    }

    if (difference > 8) {
      header.classList.add('is-hidden');
      lastScrollY = currentScrollY;
    } else if (difference < -8) {
      header.classList.remove('is-hidden');
      lastScrollY = currentScrollY;
    }
  }, {passive: true});

  header.addEventListener('focusin', () => {
    header.classList.remove('is-hidden');
  });

  const themeKey = 'paracoffee.theme';
  const themeToggle = byId('theme-toggle');
  const updateThemeControl = theme => {
    const dark = theme === 'dark';
    if (!themeToggle) return;
    themeToggle.setAttribute('aria-pressed', String(dark));
    themeToggle.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    themeToggle.querySelector('.theme-icon').textContent = dark ? '☀' : '☾';
    themeToggle.querySelector('.theme-label').textContent = dark ? 'Light' : 'Dark';
  };
  let savedTheme = null;
  try { savedTheme = localStorage.getItem(themeKey); } catch { /* Storage is optional. */ }
  const preferredTheme = savedTheme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  document.documentElement.dataset.theme = preferredTheme;
  updateThemeControl(preferredTheme);
  themeToggle?.addEventListener('click', () => {
    const nextTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = nextTheme;
    updateThemeControl(nextTheme);
    try { localStorage.setItem(themeKey, nextTheme); } catch { /* Keep the in-memory theme. */ }
  });

// LiquidGlass/Hamburger for mobile responsivity
const navToggle = document.getElementById('nav-toggle');
const mainNav = document.getElementById('main-nav');

if (navToggle && mainNav) {
  const closeMenu = () => {
    mainNav.classList.remove('is-open');
    navToggle.setAttribute('aria-expanded', 'false');
    navToggle.setAttribute('aria-label', 'Open navigation menu');
  };

  navToggle.addEventListener('click', () => {
    const isOpen = navToggle.getAttribute('aria-expanded') !== 'true';

    mainNav.classList.toggle('is-open', isOpen);
    navToggle.setAttribute('aria-expanded', String(isOpen));
    navToggle.setAttribute(
      'aria-label',
      isOpen ? 'Close navigation menu' : 'Open navigation menu'
    );
  });

  mainNav.addEventListener('click', (event) => {
    if (event.target.closest('a')) {
      closeMenu();
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && mainNav.classList.contains('is-open')) {
      closeMenu();
      navToggle.focus();
    }
  });

  document.addEventListener('click', (event) => {
    if (
      mainNav.classList.contains('is-open') &&
      !mainNav.contains(event.target) &&
      !navToggle.contains(event.target)
    ) {
      closeMenu();
    }
  });
}


  if (document.body.dataset.mode !== 'pages') {
    // Keep focus after HTMX replaces a section; link navigation works without JS.
    document.addEventListener('htmx:afterSettle', event => {
      if (event.detail.elt.id === 'station') {
        const notice = byId('station-notice');
        focus(!notice.hidden ? notice : (byId('quote').firstElementChild || byId('order-form').querySelector('.check')));
      } else if (event.detail.elt.id === 'forecast') focus(byId('forecast-output'));
    });
    document.addEventListener('htmx:beforeRequest', () => { byId('storage-notice').hidden = true; });
    for (const name of ['htmx:responseError', 'htmx:sendError', 'htmx:timeout']) {
      document.addEventListener(name, () => {
        const notice = byId('storage-notice');
        notice.textContent = 'The server didn’t confirm the request. Reload to check the current station before trying again.';
        notice.hidden = false;
      });
    }
    return;
  }

  const catalog = JSON.parse(byId('catalog-data').textContent);
  const data = JSON.parse(byId('forecast-data').textContent);
  const engine = globalThis.ParaCoffeeEngine(catalog);
  const drinkKeys = Object.keys(catalog.drinks);
  const resources = Object.entries(catalog.resources);
  const storageKey = `paracoffee.station.v1:${location.pathname.replace(/index\.html$/, '').replace(/\/$/, '')}`;
  const errors = {
    stale: 'The station changed after this quote. Review the updated order before continuing.',
    empty: 'Choose at least one cup to check the order.',
    invalid: 'Enter whole numbers within the limits and try again.',
    not_needed: 'Those tanks are already large enough for the order.',
    review: 'The station cannot complete that action as quoted. Check the order again.',
    funds: 'Not enough CrystalCoin for this plan. Try a smaller batch or reset the station.'
  };
  let state = engine.initialState();
  let pending = null;
  let canSave = true;
  const stationNotice = byId('station-notice');
  const orderForm = byId('order-form');
  const quoteBox = byId('quote');
  const resetForm = byId('reset-form');
  const forecastForm = byId('forecast-form');
  const notice = (message, kind = '', autofocus = true) => {
    stationNotice.textContent = message;
    stationNotice.className = `notice ${kind}`;
    stationNotice.hidden = !message;
    if (message && autofocus) focus(stationNotice);
  };
  function storageError() {
    canSave = false;
    const warning = byId('storage-notice');
    warning.hidden = false;
    warning.textContent = 'Browser storage is unavailable. You can still use the station, but changes may not survive a reload.';
  }
  function readState(raw) {
    if (!raw) return engine.initialState();
    const integer = (value, min = 0) => Number.isSafeInteger(value) && value >= min;
    try {
      const candidate = JSON.parse(raw);
      if (integer(candidate.revision) && integer(candidate.wallet) && candidate.wallet <= catalog.wallet_cents && integer(candidate.brewed) &&
          Array.isArray(candidate.log) && candidate.log.length <= 6 && candidate.log.every(entry => typeof entry.text === 'string' && integer(entry.cost)) &&
          resources.every(([key, item]) => integer(candidate.capacity[key], item.base) && integer(candidate.stock[key]) && candidate.stock[key] <= candidate.capacity[key])) return candidate;
    } catch { /* Corrupt or incompatible save: start fresh. */ }
    return engine.initialState();
  }
  try { state = readState(localStorage.getItem(storageKey)); } catch { storageError(); }
  function saveState(next) {
    state = next;
    if (canSave) {
      try { localStorage.setItem(storageKey, JSON.stringify(state)); } catch { storageError(); }
    }
    updateInventory();
  }
  function refreshFromStorage(force = false) {
    if (!canSave) return;
    const previous = state.revision;
    try { state = readState(localStorage.getItem(storageKey)); } catch { storageError(); }
    if (force || state.revision !== previous) updateInventory();
  }
  window.addEventListener('storage', event => {
    if (event.key !== storageKey && event.key !== null) return;
    const hadQuote = !!quoteBox.firstElementChild;
    refreshFromStorage(true);
    if (hadQuote) {
      pending = null;
      quoteBox.replaceChildren();
      notice(errors.stale, 'error', false);
    }
  });
  function updateInventory() {
    byId('balance').textContent = coin(state.wallet);
    byId('brewed').textContent = `${state.brewed} CUPS BREWED`;
    resetForm.elements.revision.value = state.revision;
    for (const [key, item] of resources) {
      const tank = document.querySelector(`[data-tank="${key}"]`);
      tank.querySelector('.tank-amount').textContent = `${state.stock[key]} / ${state.capacity[key]} ${item.unit}`;
      const progress = tank.querySelector('progress');
      progress.max = state.capacity[key];
      progress.value = state.stock[key];
    }
    if (!state.log.length) {
      byId('log').replaceChildren(node('p', 'No activity yet. Check a batch to get started.'));
      return;
    }
    const list = node('ul', '', 'events');
    for (const item of state.log) {
      const row = node('li');
      row.append(node('span', item.text));
      if (item.cost) row.append(node('strong', `−${coin(item.cost)}`));
      list.append(row);
    }
    byId('log').replaceChildren(list);
  }
  function currentOrder() {
    return [Object.fromEntries(drinkKeys.map(key => [key, orderForm.elements[key].valueAsNumber])), Number(orderForm.elements.sugar.value)];
  }
  function showQuote(cups, sugar, autofocus = true) {
    const plan = engine.quote(state, cups, sugar);
    quoteBox.replaceChildren();
    pending = null;
    if (!plan.total) {
      notice(errors.empty, 'error');
      return;
    }
    const action = plan.upgrade_cost ? 'upgrade' : Object.values(plan.lacks).some(Boolean) ? 'refill' : 'brew';
    const quote = node('div', '', 'quote-box');
    quote.tabIndex = -1;
    const title = node('h4', {upgrade: 'Tank expansion needed', refill: 'Morty’s shopping list', brew: 'Ready to brew'}[action]);
    title.append(node('span', `${plan.total} cups`));
    const list = node('ul', '', 'quote-lines');
    for (const [key, item] of resources) {
      if (!plan.required[key]) continue;
      const row = node('li');
      const amounts = [`${plan.required[key]} ${item.unit} needed`];
      if (plan.lacks[key]) amounts.push(`buy ${plan.lacks[key]} ${item.unit}`);
      if (plan.steps[key]) amounts.push(`+${plan.steps[key]} tank steps`);
      row.append(node('span', item.name), node('strong', amounts.join(' · ')));
      list.append(row);
    }
    const cost = node('p', '', 'quote-cost');
    if (action === 'upgrade') cost.append('Expansion: ', node('strong', coin(plan.upgrade_cost)), ' · refill after: ', node('strong', `${coin(plan.refill_cost)} CrystalCoin`));
    else if (action === 'refill') cost.append('Exact refill: ', node('strong', `${coin(plan.refill_cost)} CrystalCoin`));
    else cost.textContent = 'No supplies to buy. Brewing costs nothing.';
    quote.append(title, list, cost);
    if (state.wallet >= plan.refill_cost + plan.upgrade_cost) {
      const form = node('form');
      form.id = 'confirm-form';
      const button = node('button', {upgrade: 'Ask Morty to upgrade tanks', refill: 'Ask Morty to refill & brew', brew: 'Brew batch'}[action], 'primary');
      button.type = 'submit';
      form.append(button);
      quote.append(form);
      pending = {action, cups, sugar, revision: state.revision};
    } else quote.append(node('p', 'Your wallet can’t cover the full plan. Try a smaller batch.', 'cannot'));
    quoteBox.append(quote);
    if (autofocus) focus(quote);
  }
  orderForm.addEventListener('input', () => { pending = null; });
  orderForm.addEventListener('submit', event => {
    event.preventDefault();
    refreshFromStorage();
    notice('');
    showQuote(...currentOrder());
  });
  quoteBox.addEventListener('submit', event => {
    event.preventDefault();
    if (!pending) return;
    const {action, cups, sugar, revision} = pending;
    refreshFromStorage();
    const [next, error] = engine.applyAction(state, action, cups, sugar, revision);
    if (error) {
      showQuote(cups, sugar, false);
      notice(errors[error], 'error');
      return;
    }
    saveState(next);
    if (action === 'upgrade') showQuote(cups, sugar, false);
    else {
      orderForm.reset();
      quoteBox.replaceChildren();
      pending = null;
    }
    notice(state.log[0].text, 'success');
  });
  resetForm.addEventListener('submit', event => {
    event.preventDefault();
    const revision = Number(resetForm.elements.revision.value);
    refreshFromStorage();
    const [next, error] = engine.applyAction(state, 'reset', {}, 0, revision);
    if (error) {
      notice(errors[error], 'error');
      return;
    }
    saveState(next);
    orderForm.reset();
    quoteBox.replaceChildren();
    pending = null;
    resetForm.elements.confirm.checked = false;
    resetForm.closest('details').open = false;
    notice('Station reset. Your stock and 1,000 CrystalCoin are restored.', 'success');
  });
  updateInventory();

  function renderForecast(day, sugar) {
    const output = byId('forecast-output');
    output.replaceChildren();
    const index = (Date.parse(day) - Date.parse(data.start)) / 86400000;
    const record = data.predictions[index];
    if (!record || day < data.start || day > data.end) {
      output.append(node('p', 'Choose a date within the forecast window.', 'notice error'));
      return;
    }
    const cups = Object.fromEntries(data.drinks.map((key, i) => [key, record[i]]));
    const predictions = node('div', '', 'predictions');
    for (const key of drinkKeys) {
      const card = node('div', '', 'prediction');
      card.append(node('span', catalog.drinks[key].name), node('strong', cups[key]));
      predictions.append(card);
    }
    const required = engine.requirements(cups, sugar);
    const ingredients = node('ul', '', 'ingredient-grid');
    for (const [key, item] of resources) {
      const amount = node('li');
      amount.append(node('span', item.name), node('strong', `${required[key]} ${item.unit}`));
      ingredients.append(amount);
    }
    output.append(node('p', `ESTIMATED CUPS FOR ${day}`, 'forecast-date'), predictions,
      node('h4', 'Estimated ingredients for the whole day', 'forecast-subtitle'), ingredients,
      node('p', 'Daily totals are for planning across multiple batches, not a single tank load.', 'micro'));
  }
  const dayInput = byId('forecast-day');
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  const localTomorrow = [tomorrow.getFullYear(), tomorrow.getMonth() + 1, tomorrow.getDate()].map(n => String(n).padStart(2, '0')).join('-');
  dayInput.value = localTomorrow >= data.start && localTomorrow <= data.end ? localTomorrow : data.start;
  renderForecast(dayInput.value, Number(byId('forecast-sugar').value));
  forecastForm.addEventListener('submit', event => {
    event.preventDefault();
    renderForecast(dayInput.value, Number(byId('forecast-sugar').value));
    focus(byId('forecast-output'));
  });





})();

// Search bar behavior
(() => {
  const input = document.querySelector("#site-search");
  const results = document.querySelector("#search-results");

  if (!input || !results) return;

  const items = [
    {
      title: "Brew station",
      keywords: "station machine order drinks",
      target: "#station",
    },
    {
      title: "Espresso",
      keywords: "espresso coffee drink",
      target: "#station",
    },
    {
      title: "Latte",
      keywords: "latte coffee milk drink",
      target: "#station",
    },
    {
      title: "Cappuccino",
      keywords: "cappuccino coffee milk drink",
      target: "#station",
    },
    {
      title: "Resources and supplies",
      keywords: "resources supplies stock water milk coffee sugar",
      target: "#station",
    },
    {
      title: "Forecast",
      keywords: "forecast prediction estimated cups date",
      target: "#forecast",
    },
  ];

  function closeResults() {
    results.hidden = true;
    input.setAttribute("aria-expanded", "false");
  }

  function openResults() {
    results.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }

  function renderResults(query) {
    results.replaceChildren();

    const normalizedQuery = query.trim().toLowerCase();

    if (!normalizedQuery) {
      closeResults();
      return;
    }

    const matches = items.filter((item) =>
      `${item.title} ${item.keywords}`.toLowerCase().includes(normalizedQuery)
    );

    if (matches.length === 0) {
      const empty = document.createElement("p");
      empty.className = "search-empty";
      empty.textContent = "No matching results.";
      results.append(empty);
      openResults();
      return;
    }

    for (const item of matches) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "search-result";
      button.setAttribute("role", "option");
      button.textContent = item.title;

      button.addEventListener("click", () => {
        document.querySelector(item.target)?.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
        closeResults();
        input.value = "";
      });

      results.append(button);
    }

    openResults();
  }

  input.addEventListener("input", () => renderResults(input.value));

  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeResults();
      input.blur();
    }

    if (event.key === "Enter") {
      const firstResult = results.querySelector(".search-result");
      if (firstResult) firstResult.click();
    }
  });

  document.addEventListener("click", (event) => {
    if (!event.target.closest(".top-search")) closeResults();
  });
})();

