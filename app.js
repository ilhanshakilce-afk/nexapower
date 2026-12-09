// Keep bookmarks from the original hash-routed preview working.
const oldRoutes = {
  home: '', products: 'products/', services: 'electrical-services/', civil: 'civil-works/',
  projects: 'projects/', about: 'about/', contact: 'contact/'
};
const oldCategories = {
  Lighting: 'lighting', Soldering: 'soldering', 'Power Tools': 'power-tools',
  Sensors: 'sensors', 'Electrical Components': 'components'
};
const oldProducts = {
  baylight: 'lighting', floodlight: 'lighting', soldering: 'soldering', flux: 'soldering',
  grinder: 'power-tools', sensor: 'sensors', relay: 'components', clampmeter: 'components'
};
function resolveBookmark() {
  const [page, query] = location.hash.slice(1).split('?');
  const params = new URLSearchParams(query);
  let target = Object.hasOwn(oldRoutes, page) ? oldRoutes[page] : null;
  const category = oldCategories[params.get('category')];
  if (page === 'products' && category) target += category + '/';
  const [kind, id] = page.split('/');
  if (kind === 'product' && Object.hasOwn(oldProducts, id)) target = 'products/' + oldProducts[id] + '/' + id + '/';
  if (target === null) return;
  const root = document.querySelector('.brand').href;
  const next = new URL(target + 'index.html', root);
  if (page === 'contact' && params.has('item')) next.searchParams.set('item', params.get('item'));
  location.replace(next.href);
}
resolveBookmark();
window.addEventListener('hashchange', resolveBookmark);

const motionAllowed = matchMedia('(prefers-reduced-motion: no-preference)').matches;
const EASE_OUT = 'cubic-bezier(0.22, 1, 0.36, 1)';

// Frosted glass sticky header state & subtle Shanta-style hero parallax drift
const siteHeader = document.querySelector('header');
const heroPhoto = document.querySelector('.hero-stage > img');
let scrollTick = false;
function syncScrollMotion() {
  scrollTick = false;
  const y = window.scrollY || 0;
  if (siteHeader) siteHeader.classList.toggle('is-scrolled', y > 18);
  if (motionAllowed && heroPhoto && y < 1100) {
    const shift = Math.min(38, y * 0.065);
    heroPhoto.style.transform = `translate3d(0, ${shift.toFixed(1)}px, 0) scale(1.04)`;
  }
}
window.addEventListener('scroll', () => {
  if (!scrollTick) {
    scrollTick = true;
    requestAnimationFrame(syncScrollMotion);
  }
}, { passive: true });
syncScrollMotion();

// Theme toggle (Dark architectural default <-> Warm Ivory light mode)
const rootEl = document.documentElement;
if (window.self !== window.top) rootEl.classList.add('in-sim');
const themeBtn = document.querySelector('#theme-toggle');
function applyTheme(theme) {
  const isLight = theme === 'light';
  rootEl.setAttribute('data-theme', isLight ? 'light' : 'dark');
  if (themeBtn) {
    themeBtn.setAttribute('aria-pressed', String(!isLight));
    const label = themeBtn.querySelector('.theme-label');
    if (label) label.textContent = isLight ? 'Light' : 'Dark';
  }
}
try {
  const savedTheme = localStorage.getItem('nexapower-theme');
  if (savedTheme === 'light' || savedTheme === 'dark') applyTheme(savedTheme);
} catch {}
if (themeBtn) {
  themeBtn.addEventListener('click', () => {
    rootEl.classList.add('theme-sync');
    const nextTheme = rootEl.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
    applyTheme(nextTheme);
    void rootEl.offsetWidth;
    rootEl.classList.remove('theme-sync');
    try { localStorage.setItem('nexapower-theme', nextTheme); } catch {}
  });
}

// Sanmar-style full-screen curtain menu + column accordion toggles + header search popover
const drawer = document.querySelector('#drawer');
const menu = document.querySelector('#menu');
if (drawer && menu) {
  const colButtons = [...drawer.querySelectorAll('[data-col-toggle]')];
  function syncMenuColsForWidth() {
    const isNarrow = matchMedia('(max-width: 760px)').matches;
    for (const btn of colButtons) {
      const list = btn.closest('[data-menu-col]')?.querySelector('.menu-col-list');
      const expanded = !isNarrow;
      btn.setAttribute('aria-expanded', String(expanded));
      if (list) list.hidden = !expanded;
    }
  }
  syncMenuColsForWidth();
  for (const btn of colButtons) {
    btn.addEventListener('click', () => {
      const list = btn.closest('[data-menu-col]')?.querySelector('.menu-col-list');
      const next = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', String(next));
      if (list) list.hidden = !next;
    });
  }
  menu.addEventListener('click', () => {
    drawer.showModal();
    menu.setAttribute('aria-expanded', 'true');
  });
  document.querySelector('#close')?.addEventListener('click', () => drawer.close());
  drawer.addEventListener('click', e => { if (e.target === drawer) drawer.close(); });
  drawer.addEventListener('close', () => {
    menu.setAttribute('aria-expanded', 'false');
    menu.focus();
  });
}

const searchToggle = document.querySelector('#search-toggle');
const searchPop = document.querySelector('#header-search-pop');
const searchPopInput = document.querySelector('#header-search-input');
if (searchToggle && searchPop) {
  searchToggle.addEventListener('click', () => {
    const opening = searchPop.hidden;
    searchPop.hidden = !opening;
    searchToggle.setAttribute('aria-expanded', String(opening));
    if (opening) searchPopInput?.focus();
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !searchPop.hidden) {
      searchPop.hidden = true;
      searchToggle.setAttribute('aria-expanded', 'false');
      searchToggle.focus();
    }
  });
}

// Spotlight featured scope carousel with GPU-composited WAAPI swap
const spotlight = document.querySelector('#spotlight');
if (spotlight) {
  let slides = [];
  try { slides = JSON.parse(spotlight.dataset.slides || '[]'); } catch {}
  let current = 0;
  const copyEl = document.querySelector('#spotlight-copy');
  const insetCardEl = document.querySelector('#spotlight-inset-card');
  const bgEl = document.querySelector('#spotlight-bg');
  const eyebrowEl = document.querySelector('#spotlight-eyebrow');
  const subEl = document.querySelector('#spotlight-sub');
  const titleEl = document.querySelector('#spotlight-title');
  const descEl = document.querySelector('#spotlight-desc');
  const linkEl = document.querySelector('#spotlight-link');
  const insetEl = document.querySelector('#spotlight-inset');
  const insetTagEl = document.querySelector('#spotlight-inset-tag');
  const insetLabelEl = document.querySelector('#spotlight-inset-label');
  const dashBtns = [...spotlight.querySelectorAll('[data-slide-index]')];

  function showSlide(index) {
    if (!slides.length) return;
    current = (index + slides.length) % slides.length;
    const s = slides[current];
    if (bgEl) bgEl.src = s.bg;
    if (eyebrowEl) eyebrowEl.textContent = s.eyebrow;
    if (subEl) subEl.textContent = s.sub;
    if (titleEl) titleEl.textContent = s.title;
    if (descEl) descEl.textContent = s.desc;
    if (linkEl) {
      linkEl.href = s.href;
      linkEl.textContent = s.linkLabel;
    }
    if (insetEl) insetEl.src = s.inset;
    if (insetTagEl) insetTagEl.textContent = s.insetTag;
    if (insetLabelEl) insetLabelEl.textContent = s.insetLabel;
    for (const btn of dashBtns) {
      btn.setAttribute('aria-pressed', String(Number(btn.dataset.slideIndex) === current));
    }
    if (motionAllowed) {
      copyEl?.animate(
        [{ opacity: 0.35, transform: 'translateY(8px)' }, { opacity: 1, transform: 'translateY(0)' }],
        { duration: 260, easing: EASE_OUT }
      );
      insetCardEl?.animate(
        [{ opacity: 0.45, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }],
        { duration: 280, easing: EASE_OUT }
      );
    }
  }

  document.querySelector('#spotlight-prev')?.addEventListener('click', () => showSlide(current - 1));
  document.querySelector('#spotlight-next')?.addEventListener('click', () => showSlide(current + 1));
  for (const btn of dashBtns) {
    btn.addEventListener('click', () => showSlide(Number(btn.dataset.slideIndex)));
  }
}

// Progressive WAAPI scroll reveals (never traps elements invisible; GPU transform+opacity only)
if (motionAllowed && 'IntersectionObserver' in window) {
  const revealTargets = [...document.querySelectorAll('[data-reveal], [data-reveal-group]')];
  if (revealTargets.length) {
    const observer = new IntersectionObserver((entries, obs) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        obs.unobserve(entry.target);
        const items = entry.target.hasAttribute('data-reveal-group')
          ? [...entry.target.querySelectorAll('[data-reveal-item]')]
          : [entry.target];
        items.forEach((el, idx) => {
          if (el.hidden) return;
          el.animate(
            [
              { opacity: 0.42, transform: 'translateY(22px) scale(0.99)' },
              { opacity: 1, transform: 'translateY(0) scale(1)' }
            ],
            { duration: 540, delay: Math.min(idx, 6) * 65, easing: EASE_OUT, fill: 'both' }
          );
        });
      }
    }, { threshold: 0.12, rootMargin: '0px 0px -30px 0px' });

    for (const target of revealTargets) observer.observe(target);
  }
}

const params = new URLSearchParams(location.search);

// Catalogue search & sort
const search = document.querySelector('#search');
if (search) {
  const group = document.querySelector('.results');
  const cards = [...group.children];
  if (params.get('q')) search.value = params.get('q');
  function filterProducts() {
    const ordered = [...cards];
    if (document.querySelector('#sort').selectedIndex) {
      ordered.sort((a, b) => a.dataset.record.localeCompare(b.dataset.record));
    }
    const query = search.value.trim().toLowerCase();
    let count = 0;
    for (const card of ordered) {
      const hay = card.dataset.search || card.dataset.record || '';
      card.hidden = !hay.includes(query);
      if (!card.hidden) count++;
      group.append(card);
    }
    document.querySelector('#count').textContent = count + ' product' + (count === 1 ? '' : 's');
    document.querySelector('#empty').hidden = count !== 0;
  }
  search.addEventListener('input', filterProducts);
  document.querySelector('#sort').addEventListener('change', filterProducts);
  if (search.value) filterProducts();
}

// Project portfolio filters
const filters = [...document.querySelectorAll('[data-filter]')];
function selectFilter(kind) {
  let count = 0;
  for (const card of document.querySelectorAll('[data-kind]')) {
    card.hidden = kind !== 'All' && card.dataset.kind !== kind;
    if (!card.hidden) count++;
  }
  for (const button of filters) button.setAttribute('aria-pressed', String(button.dataset.filter === kind));
  document.querySelector('#project-count').textContent = count + ' project example' + (count === 1 ? '' : 's');
  document.querySelector('#no-projects').hidden = count > 0;
}
if (filters.length) {
  for (const button of filters) button.addEventListener('click', () => selectFilter(button.dataset.filter));
  selectFilter(filters.find(button => button.dataset.filter === params.get('filter'))?.dataset.filter || 'All');
}

// Quote enquiry prefill & shared local text-file download across #quote and direct desk forms
const ENQUIRY_LABELS = {
  kind: 'Enquiry type',
  item: 'Product or project',
  name: 'Name',
  email: 'Email',
  location: 'Location',
  details: 'Requirements'
};

function bindEnquiryForm(formEl, statusEl) {
  formEl.addEventListener('submit', event => {
    event.preventDefault();
    const lines = [...new FormData(formEl)]
      .filter(([, value]) => String(value).trim() !== '')
      .map(([key, value]) => (ENQUIRY_LABELS[key] || key) + ': ' + value);
    const url = URL.createObjectURL(new Blob([lines.join('\n')], { type: 'text/plain;charset=utf-8' }));
    const download = document.createElement('a');
    download.href = url;
    download.download = 'electrical-enquiry.txt';
    download.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    if (statusEl) statusEl.textContent = 'Your enquiry file is ready to save.';
  });
}

const form = document.querySelector('#quote');
if (form) {
  const fields = form.elements;
  if (['Product', 'Electrical', 'Civil'].includes(params.get('kind'))) fields.kind.value = params.get('kind');
  fields.namedItem('item').value = (params.get('item') || '').slice(0, 160);
  bindEnquiryForm(form, document.querySelector('#quote-status'));
}

for (const deskForm of document.querySelectorAll('[data-enquiry-form]')) {
  bindEnquiryForm(deskForm, deskForm.querySelector('.desk-status'));
}

// Cookie 03 Frosted-Glass Entry Gate + /cookies/ Preferences Controller
const COOKIE_KEY = 'nexapower-cookie-consent';
function readCookiePref() {
  try {
    const raw = localStorage.getItem(COOKIE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}
function saveCookiePref(analytics) {
  try {
    localStorage.setItem(COOKIE_KEY, JSON.stringify({ essential: true, analytics: Boolean(analytics), savedAt: new Date().toISOString() }));
  } catch {}
}

const cookieGate = document.querySelector('#cookie-gate');
const onCookiePage = /\/cookies(\/index\.html|\/)?$/.test(location.pathname);
const is404Page = Boolean(document.querySelector('.e404-shell'));
const isInSimulator = document.documentElement.classList.contains('in-sim');

if (cookieGate && !isInSimulator && !onCookiePage && !is404Page && !readCookiePref()) {
  if (typeof cookieGate.showModal === 'function') {
    cookieGate.showModal();
  }
}

function wireCookiePanel(panel, isModal) {
  if (!panel) return;
  const analyticsInput = panel.querySelector('[data-cookie-analytics]');
  const statusEl = panel.querySelector('.cookie-status');
  const existing = readCookiePref();
  if (analyticsInput && existing) {
    analyticsInput.checked = Boolean(existing.analytics);
  }
  panel.querySelector('[data-cookie-reject]')?.addEventListener('click', () => {
    if (analyticsInput) analyticsInput.checked = false;
    saveCookiePref(false);
    if (statusEl) statusEl.textContent = 'Essential cookies kept active; optional cookies disabled.';
    if (isModal && cookieGate.open) cookieGate.close();
  });
  panel.querySelector('[data-cookie-accept]')?.addEventListener('click', () => {
    const analyticsOn = analyticsInput ? analyticsInput.checked : false;
    saveCookiePref(analyticsOn);
    if (statusEl) statusEl.textContent = 'Cookie preferences saved locally.';
    if (isModal && cookieGate.open) cookieGate.close();
  });
  panel.querySelector('[data-cookie-reset]')?.addEventListener('click', () => {
    try { localStorage.removeItem(COOKIE_KEY); } catch {}
    if (analyticsInput) analyticsInput.checked = false;
    if (statusEl) statusEl.textContent = 'Consent reset — first-visit cookie screen will open again on homepage.';
  });
}

wireCookiePanel(cookieGate, true);
wireCookiePanel(document.querySelector('#cookie-page-panel'), false);
