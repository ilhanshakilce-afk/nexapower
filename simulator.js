const DEVICES = {
  iphone16: { w: 393, h: 852, kind: 'phone', os: 'ios', dpr: '3x', diag: '6.1"', label: 'iPhone 16' },
  iphone16pro: { w: 402, h: 874, kind: 'phone', os: 'ios', dpr: '3x', diag: '6.3"', label: 'iPhone 16 Pro' },
  iphone16promax: { w: 440, h: 956, kind: 'phone', os: 'ios', dpr: '3x', diag: '6.9"', label: 'iPhone 16 Pro Max' },
  s25: { w: 360, h: 780, kind: 'phone', os: 'android', dpr: '3x', diag: '6.2"', label: 'Samsung S25' },
  s25ultra: { w: 412, h: 915, kind: 'phone', os: 'android', dpr: '3.5x', diag: '6.9"', label: 'Samsung S25 Ultra' },
  pixel8: { w: 412, h: 915, kind: 'phone', os: 'android', dpr: '2.625x', diag: '6.2"', label: 'Pixel 8' },
  ipad11: { w: 820, h: 1180, kind: 'tablet', os: 'ios', dpr: '2x', diag: '11"', label: 'iPad 11"' },
  tabs10: { w: 876, h: 1400, kind: 'tablet', os: 'android', dpr: '2x', diag: '12.4"', label: 'Galaxy Tab S10' },
  desktop: { w: 1440, h: 900, kind: 'desktop', os: 'desktop', dpr: '1x', diag: '15.6"', label: 'Desktop 1440' }
};

const MODEL_CLASSES = Object.keys(DEVICES).map(id => `model-${id}`);
const OS_CLASSES = ['os-ios', 'os-android', 'os-desktop'];

const frameEl = document.querySelector('#device-frame');
const screenEl = document.querySelector('#device-screen');
const scalerEl = document.querySelector('#device-scaler');
const stageEl = document.querySelector('#sim-stage');
const iframeEl = document.querySelector('#sim-iframe');
const specEl = document.querySelector('#sim-spec');
const statusLeftEl = document.querySelector('#sim-status-left');
const statusRightEl = document.querySelector('#sim-status-right');
const urlReadoutEl = document.querySelector('#sim-url-readout');
const liveLinkEl = document.querySelector('#sim-open-live');
const rotateBtn = document.querySelector('#sim-rotate');
const framelessBtn = document.querySelector('#sim-frameless');
const themeBtn = document.querySelector('#sim-theme');
const zoomSelect = document.querySelector('#sim-zoom');
const backBtn = document.querySelector('#sim-back');
const reloadBtn = document.querySelector('#sim-reload');

const deviceBtns = [...document.querySelectorAll('[data-device]')];
const routeBtns = [...document.querySelectorAll('[data-route]')];

let activeDevice = 'iphone16';
let rotated = false;
let frameless = false;
let currentRoute = '../index.html';
const navStack = ['../index.html'];

function isSafeRelativeRoute(target) {
  if (!target || typeof target !== 'string') return false;
  const trimmed = target.trim();
  if (/^(javascript|data|vbscript|https?|file):/i.test(trimmed)) return false;
  return /^(\.\.\/)?[a-zA-Z0-9/_-]*(\.html)?(\?[a-zA-Z0-9=&%._+-]*)?$/.test(trimmed);
}

function getSpec() {
  return DEVICES[activeDevice] || DEVICES.iphone16;
}

function currentDimensions() {
  const spec = getSpec();
  return rotated
    ? { w: spec.h, h: spec.w, kind: spec.kind, spec }
    : { w: spec.w, h: spec.h, kind: spec.kind, spec };
}

function formatOsLabel(spec) {
  if (spec.os === 'ios') return spec.kind === 'tablet' ? 'iPadOS' : 'iOS';
  if (spec.os === 'android') return 'Android';
  return 'Desktop';
}

function updateScale() {
  const { w, h, kind, spec } = currentDimensions();
  const chromeH = frameless ? 0 : (kind === 'desktop' ? 20 : kind === 'tablet' ? 56 : 72);
  const chromeW = frameless ? 0 : (kind === 'desktop' ? 20 : kind === 'tablet' ? 40 : 28);
  const totalW = w + chromeW;
  const totalH = h + chromeH;

  screenEl.style.width = w + 'px';
  screenEl.style.height = h + 'px';
  if (specEl) {
    specEl.textContent = `${w} × ${h} · ${spec.diag} · ${spec.dpr} DPR · ${formatOsLabel(spec)}`;
  }

  const mode = zoomSelect.value;
  let scale = 1;
  if (mode === 'fit') {
    const availW = Math.max(240, stageEl.clientWidth - 40);
    const availH = Math.max(300, stageEl.clientHeight - 40);
    // Keep phones scaled against a shared reference chassis so S25 vs iPhone 16 vs 16 Pro Max show real relative size differences
    let refW = totalW;
    let refH = totalH;
    if (kind === 'phone') {
      refW = Math.max(totalW, rotated ? 1040 : 480);
      refH = Math.max(totalH, rotated ? 480 : 1040);
    } else if (kind === 'tablet') {
      refW = Math.max(totalW, rotated ? 1480 : 920);
      refH = Math.max(totalH, rotated ? 920 : 1480);
    }
    scale = Math.min(1, availW / refW, availH / refH);
  } else {
    scale = Number(mode) || 1;
  }

  const fitsH = totalH * scale <= stageEl.clientHeight - 24;
  const fitsW = totalW * scale <= stageEl.clientWidth - 24;
  if (fitsH && fitsW) {
    scalerEl.style.top = '50%';
    scalerEl.style.left = '50%';
    scalerEl.style.transformOrigin = 'center center';
    scalerEl.style.transform = `translate(-50%, -50%) scale(${scale.toFixed(4)})`;
  } else {
    scalerEl.style.top = '18px';
    scalerEl.style.left = fitsW ? '50%' : '18px';
    scalerEl.style.transformOrigin = fitsW ? 'top center' : 'top left';
    scalerEl.style.transform = `${fitsW ? 'translateX(-50%) ' : ''}scale(${scale.toFixed(4)})`;
  }
}

function renderFrameClasses() {
  const { kind, spec } = currentDimensions();
  frameEl.classList.remove(...MODEL_CLASSES, ...OS_CLASSES);
  frameEl.classList.add(`model-${activeDevice}`, `os-${spec.os}`);
  frameEl.classList.toggle('is-phone', kind === 'phone');
  frameEl.classList.toggle('is-tablet', kind === 'tablet');
  frameEl.classList.toggle('is-desktop', kind === 'desktop');
  frameEl.classList.toggle('is-frameless', frameless);
  frameEl.classList.toggle('is-rotated', rotated);

  if (statusLeftEl && statusRightEl) {
    if (spec.os === 'android') {
      statusLeftEl.textContent = '9:41 · Tue';
      statusRightEl.textContent = kind === 'tablet' ? 'Wi-Fi · 100%' : '5G · 100%';
    } else {
      statusLeftEl.textContent = '9:41';
      statusRightEl.textContent = kind === 'tablet' ? 'Wi-Fi · 100%' : '5G · 100%';
    }
  }

  rotateBtn.setAttribute('aria-pressed', String(rotated));
  framelessBtn.setAttribute('aria-pressed', String(frameless));
  for (const btn of deviceBtns) {
    btn.setAttribute('aria-pressed', String(btn.dataset.device === activeDevice));
  }
  updateScale();
}

function syncRouteUI(relPath) {
  currentRoute = relPath;
  const cleanLabel = '/' + relPath.replace(/^\.\.\//, '').replace(/index\.html$/, '');
  if (urlReadoutEl) urlReadoutEl.textContent = cleanLabel || '/';
  if (liveLinkEl) liveLinkEl.href = relPath;
  for (const btn of routeBtns) {
    btn.setAttribute('aria-pressed', String(btn.dataset.route === relPath));
  }
}

function navigateTo(relPath, pushHistory = true) {
  if (!isSafeRelativeRoute(relPath)) return;
  if (pushHistory && navStack[navStack.length - 1] !== relPath) {
    navStack.push(relPath);
  }
  iframeEl.src = relPath;
  syncRouteUI(relPath);
}

for (const btn of deviceBtns) {
  btn.addEventListener('click', () => {
    const next = btn.dataset.device;
    if (!Object.hasOwn(DEVICES, next)) return;
    activeDevice = next;
    rotated = false;
    renderFrameClasses();
  });
}

for (const btn of routeBtns) {
  btn.addEventListener('click', () => navigateTo(btn.dataset.route, true));
}

rotateBtn.addEventListener('click', () => {
  rotated = !rotated;
  renderFrameClasses();
});

framelessBtn.addEventListener('click', () => {
  frameless = !frameless;
  renderFrameClasses();
});

zoomSelect.addEventListener('change', updateScale);
window.addEventListener('resize', updateScale);

backBtn.addEventListener('click', () => {
  try {
    if (navStack.length > 1) {
      navStack.pop();
      navigateTo(navStack[navStack.length - 1], false);
      return;
    }
    iframeEl.contentWindow?.history.back();
  } catch {}
});

reloadBtn.addEventListener('click', () => {
  try {
    iframeEl.contentWindow?.location.reload();
  } catch {
    iframeEl.src = currentRoute;
  }
});

// Sync dark/light theme inside iframe
function updateThemeButton() {
  try {
    const doc = iframeEl.contentDocument;
    if (!doc) return;
    const isLight = doc.documentElement.getAttribute('data-theme') === 'light';
    themeBtn.setAttribute('aria-pressed', String(!isLight));
    themeBtn.querySelector('span').textContent = isLight ? 'Light' : 'Dark';
  } catch {}
}

themeBtn.addEventListener('click', () => {
  try {
    const doc = iframeEl.contentDocument;
    if (!doc) return;
    const toggle = doc.querySelector('#theme-toggle');
    if (toggle) {
      toggle.click();
      updateThemeButton();
    }
  } catch {}
});

const SITE_PREFIX = location.pathname.replace(/\/simulator(\/.*)?$/, '');

iframeEl.addEventListener('load', () => {
  try {
    const win = iframeEl.contentWindow;
    const doc = iframeEl.contentDocument;
    if (doc) doc.documentElement.classList.add('in-sim');
    if (win && win.location.pathname) {
      let path = win.location.pathname;
      if (SITE_PREFIX && path.startsWith(SITE_PREFIX)) {
        path = path.slice(SITE_PREFIX.length) || '/';
      }
      if (path.endsWith('/')) path += 'index.html';
      syncRouteUI('..' + path + (win.location.search || ''));
    }
    updateThemeButton();
  } catch {}
});

// Expose safe navigation guard for automated testing / deep links (?route=...)
window.nexaSimNavigate = route => navigateTo(route, true);

const initParams = new URLSearchParams(location.search);
const requestedDevice = initParams.get('device');
if (requestedDevice && Object.hasOwn(DEVICES, requestedDevice)) {
  activeDevice = requestedDevice;
}
const requestedRoute = initParams.get('route');
if (requestedRoute && isSafeRelativeRoute(requestedRoute)) {
  navigateTo(requestedRoute, true);
}

renderFrameClasses();
