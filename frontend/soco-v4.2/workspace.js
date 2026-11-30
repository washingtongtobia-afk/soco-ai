'use strict';

/*
 * SoCo V4.2 — Production Frontend Workspace Controller
 * Preserves the exact approved V4.2 layout, typography, palette, and routes
 * while connecting every screen to live FastAPI, Firestore, Firebase Auth,
 * and Google ADK / Gemini endpoints.
 */

const INDUSTRIES = [
  { value: 'construction_civil_engineering', label: 'Construction / Civil Engineering' },
  { value: 'nonprofit', label: 'Nonprofit' },
  { value: 'restaurant', label: 'Restaurant / Café' },
  { value: 'law_office', label: 'Law Office' },
  { value: 'real_estate', label: 'Real Estate' },
  { value: 'ecommerce_retail', label: 'E-commerce / Retail' },
  { value: 'beauty_salon', label: 'Beauty / Salon' },
  { value: 'fitness_healthcare', label: 'Fitness / Healthcare' },
  { value: 'education', label: 'Education' },
];

const VOICES = [
  'Professional',
  'Conversational',
  'Educational',
  'Bold & Energetic',
  'Inspirational',
  'Playful',
];

const PLATFORMS = ['LinkedIn', 'Facebook', 'Instagram'];

const GOALS = [
  'Increase brand awareness',
  'Increase engagement',
  'Generate leads and sales',
  'Educate my audience',
  'Build community relationships',
  'Establish thought leadership',
  'Promote events and announcements',
  'Maintain a consistent social presence',
];

const NAV_ITEMS = {
  chat: 'Monthly Strategist Chat',
  board: 'Strategy Board',
  saved: 'Saved Draft Captions',
  news: 'Industry News Review',
  holidays: 'Month Observances',
  settings: 'Settings',
};

const ROUTES = {
  chat: 'chat.html',
  board: 'strategy-board.html',
  saved: 'saved-captions.html',
  news: 'industry-news.html',
  holidays: 'month-observances.html',
  new: 'conversation-history.html',
  onboarding: 'onboarding.html',
  settings: 'settings.html',
  signin: 'signin.html',
  beta: 'beta.html',
};

const ICONS = {
  chat: 'M4 4h16v12H9l-5 4z',
  board: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  saved: 'M6 3h12v18l-6-4-6 4z',
  news: 'M4 4h16v16H4z M8 8h8 M8 12h8 M8 16h5',
  holidays: 'M4 6h16v15H4z M8 3v6 M16 3v6 M4 11h16',
  settings: 'M12 8a4 4 0 1 0 0 8 4 4 0 1 0 0-8 M12 2v3 M12 19v3 M2 12h3 M19 12h3 M5 5l2 2 M17 17l2 2 M5 19l2-2 M17 7l2-2',
};

const TOKEN_KEY = 'soco_auth_token';
const MODE_KEY = 'soco_auth_mode';
const ACTIVE_MONTH_KEY = 'soco_active_month';

const $ = (sel) => document.querySelector(sel);
const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;',
  })[c]);

function nowYearMonth() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
}

function parseYearMonth(ym) {
  const [y, m] = String(ym || nowYearMonth()).split('-').map(Number);
  return { year: y || new Date().getFullYear(), month: m || (new Date().getMonth() + 1) };
}

function monthNameFromYM(ym) {
  const { year, month } = parseYearMonth(ym);
  return new Date(year, month - 1, 15).toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
}

function monthOnlyFromYM(ym) {
  return monthNameFromYM(ym).split(' ')[0];
}

function industryLabel(val) {
  const found = INDUSTRIES.find((i) => i.value === val || i.label.toLowerCase() === String(val || '').toLowerCase());
  return found ? found.label : (val || INDUSTRIES[0].label);
}

function industryValue(labelOrVal) {
  const found = INDUSTRIES.find(
    (i) => i.value === labelOrVal || i.label.toLowerCase() === String(labelOrVal || '').toLowerCase()
  );
  return found ? found.value : INDUSTRIES[0].value;
}

function icon(k) {
  return `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[k] || ICONS.chat}"/></svg>`;
}

const logo = '<a class="logo" href="index.html">SoCo <b>✱</b></a>';
const btn = (label, action, cls = '', disabled = false) =>
  `<button type="button" class="${cls}" data-action="${esc(action)}" ${disabled ? 'disabled' : ''}>${esc(label)}</button>`;
const options = (arr, val) =>
  arr.map((x) => `<option value="${esc(x)}" ${x === val ? 'selected' : ''}>${esc(x)}</option>`).join('');
const heading = (ey, title, sub) =>
  `<p class="eyebrow">${esc(ey)}</p><h1>${esc(title)}</h1>${sub ? `<p class="muted">${esc(sub)}</p>` : ''}`;

let toastTimer = null;
function toast(text) {
  const el = $('#toast');
  if (!el) return;
  el.textContent = text;
  el.style.display = 'block';
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.style.display = 'none';
  }, 3000);
}

// ============================================================================
// Application Runtime State (Server-Backed; No Local Prototype Data)
// ============================================================================
const appState = {
  view: new URLSearchParams(location.search).get('view') || document.body.dataset.view || 'chat',
  loading: true,
  busy: false,
  error: null,
  token: localStorage.getItem(TOKEN_KEY) || null,
  authMode: localStorage.getItem(MODE_KEY) || 'demo', // 'authenticated' | 'demo'
  authConfig: { firebase_enabled: false, firebase_config: null, demo_enabled: true, environment: 'development' },
  user: null,
  profile: null,
  onboardingCompleted: false,
  onboardingStep: 0,
  profileDraft: emptyProfileDraft(),
  activeMonth: sessionStorage.getItem(ACTIVE_MONTH_KEY) || nowYearMonth(),
  sessions: [], // from GET /api/conversations/history
  conversation: null, // active MonthlyConversation
  boardCaptions: [], // board captions for activeMonth
  libraryCaptions: [], // saved library captions
  newsArticles: [], // discovered news articles
  observancesData: null, // from GET /api/observances
  generatedDrafts: [], // newly generated news/holiday drafts (not on board until explicitly added)
  editingId: null,
  historyOpenId: null,
  filter: 'All',
  search: '',
  platformFilter: 'All',
  monthFilter: 'All',
  statusFilter: 'All',
  selectedObservances: [], // array of observance names
  selectedPlatforms: ['LinkedIn', 'Facebook', 'Instagram'],
  settingsTab: 0,
  waitlistMessage: '',
  waitlistEmail: sessionStorage.getItem('soco-beta-email') || '',
  authNotice: '',
};

function emptyProfileDraft() {
  return {
    name: '',
    industry: INDUSTRIES[0].label,
    location: '',
    website: '',
    description: '',
    voices: ['Professional'],
    custom: '',
    audience: '',
    platforms: ['LinkedIn'],
    goals: [],
  };
}

function profileToDraft(p) {
  if (!p) return emptyProfileDraft();
  const voices = Array.isArray(p.brand_voices) && p.brand_voices.length
    ? [...p.brand_voices]
    : (p.voice ? [p.voice] : ['Professional']);
  const platforms = Array.isArray(p.preferred_platforms) && p.preferred_platforms.length
    ? [...p.preferred_platforms]
    : ['LinkedIn'];
  return {
    name: p.business_name || '',
    industry: industryLabel(p.industry),
    location: p.business_location || '',
    website: p.website || '',
    description: p.business_description || '',
    voices,
    custom: p.custom_instructions || '',
    audience: p.target_audience || '',
    platforms,
    goals: Array.isArray(p.social_goals) ? [...p.social_goals] : [],
  };
}

function setSessionAuth(token, mode) {
  appState.token = token;
  appState.authMode = mode;
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(MODE_KEY, mode);
  } else {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(MODE_KEY);
  }
}

function setActiveMonth(ym) {
  appState.activeMonth = ym;
  sessionStorage.setItem(ACTIVE_MONTH_KEY, ym);
}

// ============================================================================
// Authenticated API Helper
// ============================================================================
async function apiFetch(path, opts = {}) {
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
  if (appState.token && !opts.noAuth) {
    headers.Authorization = `Bearer ${appState.token}`;
  }
  const res = await fetch(path, { ...opts, headers });
  let data = null;
  const ct = res.headers.get('content-type') || '';
  if (ct.includes('application/json')) {
    data = await res.json();
  } else {
    data = await res.text();
  }
  if (!res.ok) {
    const err = new Error(
      (data && typeof data === 'object' && (data.detail?.message || data.detail || data.message)) ||
        `Request failed (${res.status})`
    );
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

// ============================================================================
// Firebase Auth JS Dynamic Loader (Google Sign-In, Default Scopes Only)
// ============================================================================
let firebaseLoadPromise = null;

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector(`script[src="${src}"]`);
    if (existing) return resolve();
    const s = document.createElement('script');
    s.src = src;
    s.async = true;
    s.onload = () => resolve();
    s.onerror = () => reject(new Error(`Failed to load ${src}`));
    document.head.appendChild(s);
  });
}

async function ensureFirebaseAuth(cfg) {
  if (!firebaseLoadPromise) {
    firebaseLoadPromise = (async () => {
      await loadScript('https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js');
      await loadScript('https://www.gstatic.com/firebasejs/10.14.1/firebase-auth-compat.js');
      if (!window.firebase.apps.length) {
        window.firebase.initializeApp(cfg);
      }
      return window.firebase.auth();
    })();
  }
  return firebaseLoadPromise;
}

async function handleGoogleSignIn() {
  if (!appState.authConfig.firebase_enabled || !appState.authConfig.firebase_config) {
    appState.authNotice =
      'Google Sign-In requires Firebase Web Auth configuration on this server. You can use Existing Account Sign-In or Try Interactive Demo below.';
    render();
    return;
  }

  appState.busy = true;
  appState.authNotice = '';
  render();
  try {
    const fbAuth = await ensureFirebaseAuth(appState.authConfig.firebase_config);
    // Explicitly default scopes only (openid, email, profile). Never request Gmail inbox scopes.
    const provider = new window.firebase.auth.GoogleAuthProvider();
    provider.setCustomParameters({ prompt: 'select_account' });
    const result = await fbAuth.signInWithPopup(provider);
    const idToken = await result.user.getIdToken();

    const inviteInput = $('#google-invite-code');
    const inviteCode = inviteInput ? inviteInput.value.trim() : '';
    const data = await apiFetch('/api/auth/google', {
      method: 'POST',
      noAuth: true,
      body: JSON.stringify({ id_token: idToken, invitation_code: inviteCode || null }),
    });

    setSessionAuth(data.token, 'authenticated');
    appState.user = data.user;
    appState.profile = data.profile;
    appState.onboardingCompleted = !!data.onboarding_completed;
    appState.onboardingStep = data.onboarding_step || 0;
    if (data.last_active_month) {
      setActiveMonth(
        `${data.last_active_month.year}-${String(data.last_active_month.month).padStart(2, '0')}`
      );
    }
    location.href = data.onboarding_completed ? 'chat.html' : 'onboarding.html';
  } catch (err) {
    if (err.status === 403 && err.data?.detail?.code === 'beta_waitlist_pending') {
      appState.waitlistEmail = err.data.detail.email || '';
      appState.waitlistMessage =
        err.data.detail.message || 'Your account is on the SoCo private beta waitlist.';
      appState.view = 'pending';
    } else if (err.code === 'auth/operation-not-allowed') {
      appState.authNotice =
        'Google Sign-In is not yet enabled in Firebase Console → Authentication → Sign-in method for this project.';
    } else if (err.code === 'auth/popup-closed-by-user') {
      appState.authNotice = 'Google Sign-In popup was closed before completing sign-in.';
    } else {
      appState.authNotice = err.message || 'Google Sign-In did not complete.';
    }
  } finally {
    appState.busy = false;
    render();
  }
}

async function startIsolatedDemo(preferredIndustryLabel = null) {
  appState.busy = true;
  render();
  try {
    const chosen =
      preferredIndustryLabel ||
      sessionStorage.getItem('soco-demo-industry') ||
      'Construction / Civil Engineering';
    const data = await apiFetch('/api/auth/demo-login', {
      method: 'POST',
      noAuth: true,
      body: JSON.stringify({ industry: industryValue(chosen) }),
    });
    sessionStorage.removeItem('soco-launch-demo');
    setSessionAuth(data.token, 'demo');
    appState.user = data.user;
    appState.profile = data.profile;
    appState.onboardingCompleted = true;
    appState.profileDraft = profileToDraft(data.profile);
    appState.selectedPlatforms = [...(data.profile.preferred_platforms || PLATFORMS)];
    if (document.body.dataset.view === 'signin' || document.body.dataset.view === 'beta') {
      location.href = 'chat.html';
      return;
    }
    await loadWorkspaceData();
  } catch (err) {
    appState.error = err.message || 'Unable to start interactive demo.';
    toast(appState.error);
  } finally {
    appState.busy = false;
    render();
  }
}

// ============================================================================
// Data Loading per Route
// ============================================================================
async function loadSessionsAndConversation(targetYM = null) {
  const history = await apiFetch('/api/conversations/history');
  appState.sessions = Array.isArray(history) ? history : [];

  let ym = targetYM || appState.activeMonth;
  if (!ym) ym = nowYearMonth();
  const { year, month } = parseYearMonth(ym);

  // Open or create monthly session without creating duplicates
  const createdResp = await apiFetch('/api/conversations', {
    method: 'POST',
    body: JSON.stringify({ year, month }),
  });
  appState.conversation = createdResp.conversation;
  setActiveMonth(`${year}-${String(month).padStart(2, '0')}`);

  // Refresh history list if new month was added
  if (createdResp.created_new) {
    const updatedHistory = await apiFetch('/api/conversations/history');
    appState.sessions = Array.isArray(updatedHistory) ? updatedHistory : [];
  }
}

async function loadBoardCaptions() {
  const { year } = parseYearMonth(appState.activeMonth);
  const mName = monthOnlyFromYM(appState.activeMonth);
  const caps = await apiFetch(
    `/api/captions?month=${encodeURIComponent(mName)}&year=${year}&board_only=true`
  );
  appState.boardCaptions = Array.isArray(caps) ? caps : [];
}

async function loadLibraryCaptions() {
  const caps = await apiFetch('/api/captions?saved_only=true');
  appState.libraryCaptions = Array.isArray(caps) ? caps : [];
}

async function loadNewsArticles() {
  const arts = await apiFetch('/api/news');
  appState.newsArticles = Array.isArray(arts) ? arts : [];
}

async function loadObservances() {
  const { year, month } = parseYearMonth(appState.activeMonth);
  const data = await apiFetch(`/api/observances?year=${year}&month=${month}`);
  appState.observancesData = data;
}

async function loadWorkspaceData() {
  if (!appState.profile) return;
  appState.profileDraft = profileToDraft(appState.profile);
  if (appState.profile.preferred_platforms?.length) {
    appState.selectedPlatforms = [...appState.profile.preferred_platforms];
  }
  await loadSessionsAndConversation();

  if (appState.view === 'chat' || appState.view === 'board') {
    await loadBoardCaptions();
  } else if (appState.view === 'saved') {
    await loadLibraryCaptions();
  } else if (appState.view === 'news') {
    await loadNewsArticles();
  } else if (appState.view === 'holidays') {
    await loadObservances();
  } else if (appState.view === 'new') {
    const history = await apiFetch('/api/conversations/history');
    appState.sessions = Array.isArray(history) ? history : [];
  }
}

async function bootstrap() {
  appState.loading = true;
  render();

  try {
    appState.authConfig = await apiFetch('/api/auth/config', { noAuth: true });
  } catch {
    appState.authConfig = { firebase_enabled: false, firebase_config: null, demo_enabled: true };
  }

  const isPublicAuthPage = ['signin', 'beta'].includes(appState.view);

  // If landing page clicked "Try Interactive Demo", launch an isolated demo session immediately
  if (sessionStorage.getItem('soco-launch-demo') === '1' && !isPublicAuthPage) {
    appState.loading = false;
    await startIsolatedDemo();
    return;
  }

  if (appState.token) {
    try {
      const sess = await apiFetch('/api/auth/session');
      appState.user = sess.user;
      appState.authMode = sess.is_demo ? 'demo' : 'authenticated';
      appState.profile = sess.profile;
      appState.onboardingCompleted = !!sess.onboarding_completed;
      appState.onboardingStep = sess.onboarding_step || 0;

      if (!sess.authorized) {
        appState.waitlistEmail = sess.user?.email || '';
        appState.waitlistMessage = 'Your account is on the SoCo private beta waitlist pending approval.';
        appState.view = 'pending';
        appState.loading = false;
        render();
        return;
      }

      if (!sessionStorage.getItem(ACTIVE_MONTH_KEY) && sess.last_active_month) {
        setActiveMonth(
          `${sess.last_active_month.year}-${String(sess.last_active_month.month).padStart(2, '0')}`
        );
      }

      // Incomplete onboarding recovery for authenticated users
      if (!sess.is_demo && !sess.onboarding_completed && !isPublicAuthPage && appState.view !== 'onboarding') {
        location.href = 'onboarding.html';
        return;
      }

      if (appState.view === 'onboarding') {
        appState.profileDraft = sess.profile ? profileToDraft(sess.profile) : emptyProfileDraft();
        appState.onboardingStep = Math.min(3, Math.max(0, sess.onboarding_step || 0));
      } else if (!isPublicAuthPage) {
        await loadWorkspaceData();
      }
    } catch {
      // Invalid or expired token
      setSessionAuth(null, 'demo');
    }
  }

  // If on a workspace page without an active session:
  // - If interactive demo is enabled, initialize an isolated demo workspace so reviewers can explore immediately.
  // - Otherwise direct to Sign In.
  if (!appState.token && !isPublicAuthPage) {
    if (appState.view === 'onboarding') {
      // Allow onboarding page to show empty form if demo is enabled, or redirect to signin
      if (appState.authConfig.demo_enabled) {
        appState.profileDraft = emptyProfileDraft();
      } else {
        location.href = 'signin.html';
        return;
      }
    } else if (appState.authConfig.demo_enabled) {
      appState.loading = false;
      await startIsolatedDemo();
      return;
    } else {
      location.href = 'signin.html';
      return;
    }
  }

  appState.loading = false;
  render();
}

// ============================================================================
// Navigation & Shared UI Builders (Exact Approved V4.2 Markup & Classes)
// ============================================================================
function go(v) {
  if (ROUTES[v] && document.body.dataset.view !== v) {
    location.href = ROUTES[v];
    return;
  }
  appState.view = v;
  appState.filter = 'All';
  appState.search = '';
  appState.platformFilter = 'All';
  appState.monthFilter = 'All';
  appState.statusFilter = 'All';
  appState.editingId = null;
  appState.historyOpenId = null;
  render();
}

function field(label, k, p = appState.profileDraft) {
  return `<label for="${k}">${label}</label><input id="${k}" data-field="${k}" value="${esc(p[k])}">`;
}

function area(label, k) {
  return `<label for="${k}">${label}</label><textarea id="${k}" data-field="${k}">${esc(appState.profileDraft[k])}</textarea>`;
}

function choices(arr, k) {
  return arr
    .map(
      (x) =>
        `<label class="choice"><input type="checkbox" data-choice="${k}" value="${esc(x)}" ${
          appState.profileDraft[k].includes(x) ? 'checked' : ''
        }>${esc(x)}</label>`
    )
    .join('');
}

function shell(content) {
  const prof = appState.profile || {
    business_name: 'SoCo Workspace',
    industry: INDUSTRIES[0].value,
    business_location: '',
  };
  const sessionButtons = appState.sessions.length
    ? appState.sessions
        .map((s) => {
          const ym = `${s.year}-${String(s.month).padStart(2, '0')}`;
          return btn(monthNameFromYM(ym), `month:${ym}`, ym === appState.activeMonth ? 'active' : '');
        })
        .join('')
    : btn(monthNameFromYM(appState.activeMonth), `month:${appState.activeMonth}`, 'active');

  const modeBadge =
    appState.authMode === 'demo'
      ? 'Interactive demo'
      : esc(appState.user?.email || 'Authenticated');

  return `<div class="layout">
    <aside class="side">
      ${logo}
      <div class="profile">
        <b>${esc(prof.business_name)}</b><br>
        <span class="muted">${esc(industryLabel(prof.industry))}<br>${esc(prof.business_location)}</span>
      </div>
      ${btn('+ New Month', 'new', 'primary')}
      <small>MONTHLY SESSIONS</small>
      <div class="sessions">${sessionButtons}</div>
      <small>WORKSPACE</small>
      <nav>${Object.entries(NAV_ITEMS)
        .map(
          ([k, label]) =>
            `<button type="button" class="navitem ${appState.view === k ? 'active' : ''}" data-action="go:${k}">${icon(k)}${label}</button>`
        )
        .join('')}</nav>
      <a href="index.html">Back to home</a>
      <a href="design-directory.html">Design directory</a>
    </aside>
    <main class="main">
      <header class="top">
        <b>${esc(monthNameFromYM(appState.activeMonth))} Strategy Session</b>
        <span class="tag">${modeBadge}</span>
      </header>
      <div class="content">${content}</div>
    </main>
  </div>`;
}

function displayStatus(raw) {
  return String(raw || 'draft').toLowerCase() === 'approved' ? 'Approved' : 'Draft';
}

function captionBodyWithTags(c) {
  const text = c.caption_text || c.text || '';
  const tags = Array.isArray(c.hashtags) && c.hashtags.length ? `\n\n${c.hashtags.join(' ')}` : '';
  return text.includes('#') ? text : text + tags;
}

function postCard(c, source) {
  const isEditing = appState.editingId === c.id;
  const statusLabel = displayStatus(c.status);
  const versionNum = c.current_version || c.version_number || 1;
  const history = Array.isArray(c.version_history) ? c.version_history : [];
  const showHistory = appState.historyOpenId === c.id && history.length > 0;
  const fullText = captionBodyWithTags(c);

  const actionButtons =
    source === 'board'
      ? `${btn('Save draft', `save:${source}:${c.id}`)}`
      : source === 'generated'
      ? `${btn(c.in_strategy_board ? 'On Strategy Board' : 'Add to Strategy', `add:${source}:${c.id}`, c.in_strategy_board ? '' : 'primary', !!c.in_strategy_board)}${btn('Save draft', `save:${source}:${c.id}`)}`
      : `${btn('Duplicate', `duplicate:${source}:${c.id}`)}${btn('Delete', `delete:${source}:${c.id}`, 'danger')}`;

  const historyBtn =
    history.length > 0
      ? btn(showHistory ? 'Hide history' : `History (v${versionNum})`, `toggleHistory:${c.id}`)
      : '';

  const historyHtml = showHistory
    ? `<div class="history-box"><b>Revision history</b>${history
        .slice()
        .reverse()
        .map(
          (v) =>
            `<div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--line)"><small>Version ${v.version}${
              v.note ? ` · ${esc(v.note)}` : ''
            }</small><p style="white-space:pre-wrap;margin:4px 0">${esc(v.caption_text || v.text)}</p>${btn(
              `Restore v${v.version}`,
              `restore:${source}:${c.id}:${v.version}`
            )}</div>`
        )
        .join('')}</div>`
    : '';

  return `<article class="card">
    <div class="row between">
      <span class="tag">${esc(c.platform)} · Week ${c.week_number || 1}${versionNum > 1 ? ` · v${versionNum}` : ''}</span>
      <span class="tag ${statusLabel === 'Approved' ? 'approved' : 'draft'}">${statusLabel}</span>
    </div>
    <h2 style="margin-top:12px">${esc(c.concept_title || 'Draft Caption')}</h2>
    ${
      isEditing
        ? `<textarea id="edit-text">${esc(c.caption_text || c.text || '')}</textarea>
           <div class="row" style="margin-top:10px">
             ${btn('Save edit', `editSave:${source}:${c.id}`, 'primary', appState.busy)}
             ${btn('Cancel', 'cancelEdit')}
           </div>`
        : `<p style="white-space:pre-wrap">${esc(fullText)}</p>
           <div class="row">
             ${btn('Edit', `edit:${c.id}`)}
             ${btn('Copy', `copy:${source}:${c.id}`)}
             ${btn(statusLabel === 'Approved' ? 'Undo approval' : 'Approve', `approve:${source}:${c.id}`)}
             ${actionButtons}
             ${historyBtn}
           </div>
           ${historyHtml}`
    }
  </article>`;
}

// ============================================================================
// Screen Renderers (Exact Approved Layouts)
// ============================================================================
function renderChat() {
  const conv = appState.conversation || {
    messages: [{ role: 'model', content: `What do you have going on for ${monthOnlyFromYM(appState.activeMonth)}?` }],
    holiday_offer_pending: false,
  };
  const msgs = conv.messages || [];
  const recentCaps = appState.boardCaptions.slice(-4);

  return `<div class="chat">
    ${heading('YOUR AI SOCIAL STRATEGIST', 'Monthly Strategist Chat', '')}
    <div class="row">
      ${btn('View Board', 'go:board')}
      ${btn('Discover News', 'go:news')}
      ${btn('Month Observances', 'go:holidays')}
    </div>
    ${msgs
      .map(
        (m) =>
          `<div class="msg ${m.role === 'user' ? 'user' : ''}"><small>${
            m.role === 'user' ? 'You' : 'SoCo'
          }</small><br>${esc(m.content || m.text || '')}</div>`
      )
      .join('')}
    ${recentCaps.length ? recentCaps.map((c) => postCard(c, 'board')).join('') : ''}
    ${
      conv.holiday_offer_pending
        ? `<div class="card">
            <b>Would you also like to incorporate relevant social media holidays and industry observances?</b>
            <div class="row" style="margin-top:10px">
              ${btn('Yes, show me relevant holidays', 'holidayOffer:accept', 'primary', appState.busy)}
              ${btn('No, continue with my strategy', 'holidayOffer:decline', '', appState.busy)}
            </div>
          </div>`
        : ''
    }
    <form id="chat-form" class="composer">
      <textarea required id="message" placeholder="Message SoCo..." ${appState.busy ? 'disabled' : ''}></textarea>
      <div class="row between">
        <small>Nothing posts automatically.</small>
        <button type="submit" class="primary" ${appState.busy ? 'disabled' : ''}>${
          appState.busy ? 'Generating...' : 'Send'
        }</button>
      </div>
    </form>
  </div>`;
}

function renderBoard() {
  const caps = appState.boardCaptions;
  const draftCount = caps.filter((c) => displayStatus(c.status) === 'Draft').length;
  const approvedCount = caps.filter((c) => displayStatus(c.status) === 'Approved').length;

  return (
    heading('YOUR MONTHLY STRATEGY', 'Strategy Board', 'Review and refine your four-week content strategy.') +
    `<div class="grid">
      <div class="card metric"><strong>${caps.length}</strong>Content ideas</div>
      <div class="card metric"><strong>${draftCount}</strong>Drafts</div>
      <div class="card metric"><strong>${approvedCount}</strong>Approved</div>
    </div>
    <div class="row">
      ${btn('Chat with SoCo', 'go:chat', 'primary')}
      <select id="filter" style="width:auto">${options(['All', 'Week 1', 'Week 2', 'Week 3', 'Week 4'], appState.filter)}</select>
    </div>` +
    [1, 2, 3, 4]
      .filter((w) => appState.filter === 'All' || appState.filter === `Week ${w}`)
      .map((w) => {
        const weekCaps = caps.filter((c) => Number(c.week_number || 1) === w || (w === 4 && Number(c.week_number) > 4));
        return `<h2 style="margin-top:24px">Week ${w}</h2>${
          weekCaps.length
            ? weekCaps.map((c) => postCard(c, 'board')).join('')
            : '<div class="card empty">No content planned yet.</div>'
        }`;
      })
      .join('')
  );
}

function renderSaved() {
  const monthOptions = ['All'];
  const seenMonths = new Set();
  for (const s of appState.sessions) {
    const label = `${s.month_name} ${s.year}`;
    if (!seenMonths.has(label)) {
      seenMonths.add(label);
      monthOptions.push(label);
    }
  }
  for (const c of appState.libraryCaptions) {
    const label = `${c.month} ${c.year}`;
    if (!seenMonths.has(label)) {
      seenMonths.add(label);
      monthOptions.push(label);
    }
  }

  const filtered = appState.libraryCaptions.filter((c) => {
    const pltMatch = appState.platformFilter === 'All' || c.platform === appState.platformFilter;
    const mMatch = appState.monthFilter === 'All' || `${c.month} ${c.year}` === appState.monthFilter;
    const stMatch = appState.statusFilter === 'All' || displayStatus(c.status) === appState.statusFilter;
    const q = appState.search.trim().toLowerCase();
    const qMatch =
      !q ||
      `${c.concept_title || ''} ${c.caption_text || ''} ${(c.hashtags || []).join(' ')}`
        .toLowerCase()
        .includes(q);
    return pltMatch && mMatch && stMatch && qMatch;
  });

  return (
    heading('YOUR CONTENT LIBRARY', 'Saved Draft Captions', 'Your ideas, saved and ready whenever you need them.') +
    `<div class="row filters">
      <input id="search" placeholder="Search captions" value="${esc(appState.search)}">
      <select id="platformFilter">${options(['All', ...PLATFORMS], appState.platformFilter)}</select>
      <select id="monthFilter">${options(monthOptions, appState.monthFilter)}</select>
      <select id="statusFilter">${options(['All', 'Draft', 'Approved'], appState.statusFilter)}</select>
    </div>` +
    (filtered.length
      ? filtered.map((c) => postCard(c, 'saved')).join('')
      : '<div class="card empty">No matching saved captions.</div>')
  );
}

function newsStatusLabel(raw) {
  const s = String(raw || 'pending').toLowerCase();
  if (s === 'approved' || s === 'approved_awaiting_platforms') return 'Approved';
  if (s === 'rejected') return 'Skipped';
  return 'Pending';
}

function renderNews() {
  const filtered = appState.newsArticles.filter(
    (a) => appState.filter === 'All' || newsStatusLabel(a.approval_status) === appState.filter
  );
  const availPlatforms = appState.profile?.preferred_platforms?.length
    ? appState.profile.preferred_platforms
    : PLATFORMS;

  return (
    heading(
      'STAY RELEVANT IN YOUR INDUSTRY',
      'Industry News Review',
      'Discover relevant news and turn industry insights into meaningful social content.'
    ) +
    `<form id="news-form" class="row filters" style="margin-top:15px">
      <input id="topic" placeholder="Optional topic" ${appState.busy ? 'disabled' : ''}>
      <button type="submit" class="primary" ${appState.busy ? 'disabled' : ''}>${
        appState.busy ? 'Searching...' : 'Find relevant news'
      }</button>
    </form>
    <select id="filter" style="margin-top:12px">${options(['All', 'Pending', 'Approved', 'Skipped'], appState.filter)}</select>` +
    (filtered.length
      ? filtered
          .map((a) => {
            const st = newsStatusLabel(a.approval_status);
            const safeUrl =
              a.url && (a.url.startsWith('http://') || a.url.startsWith('https://')) ? a.url : '';
            return `<div class="card">
              <span class="tag ${st === 'Approved' ? 'approved' : ''}">${st}</span>
              <h2 style="margin-top:10px">${esc(a.title)}</h2>
              <small>${esc(a.source)} · ${esc(a.publication_date)}</small>
              ${
                safeUrl
                  ? `<div><a class="source-link" href="${esc(safeUrl)}" target="_blank" rel="noopener noreferrer">Read original source ↗</a></div>`
                  : ''
              }
              <p>${esc(a.summary)}</p>
              <p><b>Suggested angle:</b> ${esc(a.relevance)}</p>
              <div class="row">
                ${btn(st === 'Approved' ? 'Undo approval' : 'Approve article', `newsStatus:${a.id}:${st === 'Approved' ? 'pending' : 'approved'}`, '', appState.busy)}
                ${btn(st === 'Skipped' ? 'Restore' : 'Skip article', `newsStatus:${a.id}:${st === 'Skipped' ? 'pending' : 'rejected'}`, '', appState.busy)}
              </div>
              ${
                st === 'Approved'
                  ? `<div class="row" style="margin-top:12px">
                      <select id="news-platform-${esc(a.id)}" style="width:auto">${options(availPlatforms, availPlatforms[0])}</select>
                      ${btn('Generate caption', `newsGenerate:${a.id}`, 'primary', appState.busy)}
                    </div>`
                  : ''
              }
            </div>`;
          })
          .join('')
      : '<div class="card empty">Discover news when you are ready.</div>') +
    appState.generatedDrafts.map((c) => postCard(c, 'generated')).join('')
  );
}

function renderHolidays() {
  const data = appState.observancesData;
  const items = (data?.observances || []).filter(
    (o) => appState.filter === 'All' || o.category_label === appState.filter
  );

  return (
    heading('COMPLEMENT YOUR CONTENT STRATEGY', 'Month Observances', 'Choose the observances that fit your business.') +
    `<div class="row between">
      <b>${esc(monthNameFromYM(appState.activeMonth))}</b>
      <select id="filter" style="width:auto">${options(
        ['All', 'Industry specific', 'National observance', 'Business & community'],
        appState.filter
      )}</select>
    </div>
    <p class="muted">Tailored for ${esc(industryLabel(appState.profile?.industry))} in ${esc(
      appState.profile?.business_location || 'your area'
    )}.</p>` +
    (items.length
      ? items
          .map(
            (o) => `<div class="card row">
              <div class="date">${esc(o.month_abbr)}<br>${o.day}</div>
              <div style="flex:1">
                <b>${esc(o.name)}</b><br>
                <small>${esc(o.category_label)} · ${esc(o.date_str)}</small>
                <p>${esc(o.suggested_angle || o.description)}</p>
              </div>
              <input aria-label="Select ${esc(o.name)}" type="checkbox" data-holiday="${esc(o.name)}" ${
                appState.selectedObservances.includes(o.name) ? 'checked' : ''
              }>
            </div>`
          )
          .join('')
      : '<div class="card empty">No observances for this category in this month.</div>') +
    `<div class="card">
      <b>Platforms</b>
      ${PLATFORMS.map(
        (p) =>
          `<label class="choice"><input type="checkbox" data-platform="${esc(p)}" ${
            appState.selectedPlatforms.includes(p) ? 'checked' : ''
          }>${esc(p)}</label>`
      ).join('')}
      <div class="row">
        ${btn('Clear', 'clearHolidays')}
        ${btn(
          appState.busy ? 'Generating...' : 'Generate selected captions',
          'generateHolidays',
          'primary',
          appState.busy
        )}
      </div>
    </div>` +
    appState.generatedDrafts.map((c) => postCard(c, 'generated')).join('')
  );
}

function renderNewMonth() {
  return (
    heading('MONTHLY SESSIONS', 'Start a new month', 'Your business profile carries over.') +
    `<div class="card">
      <label for="new-month">Month and year</label>
      <input id="new-month" type="month" value="${esc(appState.activeMonth || nowYearMonth())}">
      <div class="row" style="margin-top:15px">
        ${btn('Cancel', 'go:chat')}
        ${btn('Start or open strategy session', 'createMonth', 'primary', appState.busy)}
      </div>
    </div>
    <h2>Conversation history</h2>` +
    (appState.sessions.length
      ? appState.sessions
          .map((s) => {
            const ym = `${s.year}-${String(s.month).padStart(2, '0')}`;
            return `<div class="card row between">
              <div>
                <b>${esc(s.month_name)} ${s.year}</b>
                <p class="muted">${s.caption_count ?? 0} content ideas</p>
              </div>
              ${btn('Open conversation', `month:${ym}`)}
            </div>`;
          })
          .join('')
      : '<div class="card empty">No monthly conversations yet.</div>')
  );
}

function profileFields(stepIndex) {
  const industryNames = INDUSTRIES.map((i) => i.label);
  if (stepIndex === 0) {
    return (
      field('Business name', 'name') +
      `<label for="industry-select">Industry</label><select id="industry-select" data-field="industry">${options(
        industryNames,
        appState.profileDraft.industry
      )}</select>` +
      field('Business location', 'location') +
      field('Website (optional)', 'website') +
      area('About your business', 'description')
    );
  }
  if (stepIndex === 1) {
    return choices(VOICES, 'voices') + area('Additional writing instructions', 'custom');
  }
  if (stepIndex === 2) {
    return area('Target audience', 'audience') + choices(PLATFORMS, 'platforms');
  }
  return choices(GOALS, 'goals');
}

function renderSettings() {
  const tabs = ['Business Profile', 'Brand Voice', 'Social Platforms', 'Audience & Goals', 'Account'];
  const tabBody =
    appState.settingsTab === 4
      ? `<h2>Your account</h2>
         <p>${
           appState.authMode === 'demo'
             ? 'Isolated interactive demo session — separate from authenticated accounts.'
             : `Signed in as <b>${esc(appState.user?.email || '')}</b>.`
         }</p>
         ${btn('Sign out', 'signout')}`
      : (appState.settingsTab === 2
          ? choices(PLATFORMS, 'platforms') +
            '<p class="muted">No account connections required. Nothing posts automatically.</p>'
          : appState.settingsTab === 3
          ? area('Target audience', 'audience') + choices(GOALS, 'goals')
          : profileFields(appState.settingsTab)) +
        `<div class="row" style="margin-top:20px">
          ${btn('Discard changes', 'discard')}
          ${btn(appState.busy ? 'Saving...' : 'Save changes', 'saveProfile', 'primary', appState.busy)}
        </div>`;

  return (
    heading(
      'PERSONALIZE YOUR EXPERIENCE',
      'Settings',
      'Manage your business information and how SoCo creates content for you.'
    ) +
    `<div class="row">${tabs
      .map((t, i) => btn(t, `settings:${i}`, appState.settingsTab === i ? 'primary' : ''))
      .join('')}</div>
    <div class="card">${tabBody}</div>`
  );
}

function renderAuth() {
  let content = '';
  if (appState.view === 'signin') {
    const fbReady = !!appState.authConfig.firebase_enabled;
    content = `<h1>Welcome to SoCo.</h1>
      <p>Your entire month of social content starts with one conversation.</p>
      <button type="button" data-action="google" ${appState.busy ? 'disabled' : ''}>
        <span class="google">G</span>${appState.busy ? 'Signing in...' : 'Continue with Google'}
      </button>
      <p class="muted">${
        fbReady
          ? 'Sign in securely with Google. Private beta membership is verified on the server.'
          : 'Google Sign-In requires Firebase project configuration on this environment.'
      }</p>
      ${appState.authNotice ? `<div class="notice">${esc(appState.authNotice)}</div>` : ''}
      ${btn('Request Beta Access', 'go:beta')}
      ${appState.authConfig.demo_enabled ? btn('Try Interactive Demo', 'launchDemo') : ''}
      <div class="auth-divider">
        <details class="auth-details">
          <summary>Have a beta invitation code or existing account?</summary>
          <div style="margin-top:10px">
            <label for="google-invite-code">Beta invitation code (optional for Google Sign-In)</label>
            <input id="google-invite-code" type="text" placeholder="SOCO-XXXX-XXXX">
          </div>
          <form id="email-login-form" style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line)">
            <small><b>Existing account sign-in</b></small>
            <label for="login-email">Email address</label>
            <input id="login-email" type="email" required placeholder="you@business.com">
            <label for="login-password">Password</label>
            <input id="login-password" type="password" required placeholder="Password">
            <button type="submit" class="primary" style="margin-top:10px" ${appState.busy ? 'disabled' : ''}>Sign In</button>
          </form>
          <form id="invite-register-form" style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line)">
            <small><b>Create account with beta invitation code</b></small>
            <label for="reg-code">Invitation code</label>
            <input id="reg-code" type="text" required placeholder="SOCO-XXXX-XXXX">
            <label for="reg-email">Email address</label>
            <input id="reg-email" type="email" required placeholder="you@business.com">
            <label for="reg-password">Password</label>
            <input id="reg-password" type="password" required minlength="8" placeholder="At least 8 characters">
            <label for="reg-biz">Business name</label>
            <input id="reg-biz" type="text" required placeholder="Your business name">
            <label for="reg-industry">Industry</label>
            <select id="reg-industry">${INDUSTRIES.map((i) => `<option value="${esc(i.value)}">${esc(i.label)}</option>`).join('')}</select>
            <label for="reg-location">Business location</label>
            <input id="reg-location" type="text" required placeholder="City, State">
            <label for="reg-desc">About your business</label>
            <textarea id="reg-desc" required minlength="10" placeholder="Services, mission, or specialties"></textarea>
            <button type="submit" class="primary" style="margin-top:10px" ${appState.busy ? 'disabled' : ''}>Redeem Invitation &amp; Create Account</button>
          </form>
        </details>
      </div>`;
  } else if (appState.view === 'beta') {
    content = `<h1>Be among the first.</h1>
      <p>Request early access to SoCo.</p>
      <form id="beta-form">
        <label for="beta-email">Email address</label>
        <input type="email" id="beta-email" value="${esc(appState.waitlistEmail)}" required placeholder="you@business.com">
        <button type="submit" class="primary" ${appState.busy ? 'disabled' : ''}>${
          appState.busy ? 'Submitting...' : 'Request Beta Access'
        }</button>
      </form>
      <small>Your request is saved securely to our private beta waitlist.</small>`;
  } else if (appState.view === 'pending') {
    content = `<h1>You're on the beta waitlist.</h1>
      <p>${esc(
        appState.waitlistMessage ||
          'We have saved your private beta request and will notify you once your access is approved.'
      )}</p>
      ${appState.waitlistEmail ? `<p class="muted">Registered email: <b>${esc(appState.waitlistEmail)}</b></p>` : ''}
      ${appState.authConfig.demo_enabled ? btn('Try Interactive Demo', 'launchDemo', 'primary') : ''}
      ${btn('Back to Sign In', 'go:signin')}`;
  } else if (appState.view === 'onboarding') {
    const titles = [
      'Let’s get to know your business.',
      'How does your brand sound?',
      'Who are you trying to reach?',
      'What are your social media goals?',
    ];
    content = `<p class="eyebrow">STEP ${appState.onboardingStep + 1} OF 4</p>
      <div class="progress"><b style="width:${(appState.onboardingStep + 1) * 25}%"></b></div>
      <h1>${titles[appState.onboardingStep]}</h1>
      ${profileFields(appState.onboardingStep)}
      ${appState.onboardingStep ? btn('Back', 'backStep', '', appState.busy) : ''}
      ${btn(
        appState.busy ? 'Saving...' : appState.onboardingStep === 3 ? 'Complete setup' : 'Continue',
        'nextStep',
        'primary',
        appState.busy
      )}`;
  } else if (appState.view === 'welcome') {
    const p = appState.profileDraft;
    content = `<h1>You're ready to go!</h1>
      <div class="summary">
        <h2>${esc(p.name)}</h2>
        <p>${esc(p.industry)} · ${esc(p.location)}</p>
        <p><b>Brand voice:</b> ${esc(p.voices.join(', '))}</p>
        <p><b>Platforms:</b> ${esc(p.platforms.join(', '))}</p>
        <p><b>Goals:</b> ${esc(p.goals.join(', ') || 'Not selected')}</p>
      </div>
      ${btn('Start my first strategy', 'startFirstStrategy', 'primary')}`;
  }

  return `<main class="auth">
    ${logo}
    <div class="card">${content}</div>
    <a href="index.html">Back to home</a> · <a href="design-directory.html">Design directory</a>
  </main>`;
}

function render() {
  const root = $('#app');
  if (!root) return;

  if (appState.loading) {
    const isAuth = ['signin', 'beta', 'pending', 'onboarding', 'welcome'].includes(appState.view);
    root.innerHTML = isAuth
      ? `<main class="auth">${logo}<div class="card"><p class="muted">Loading SoCo...</p></div></main>`
      : shell('<div class="card empty">Loading your strategy workspace...</div>');
    return;
  }

  if (['signin', 'beta', 'pending', 'onboarding', 'welcome'].includes(appState.view)) {
    root.innerHTML = renderAuth();
    return;
  }

  let bodyHtml = '';
  if (appState.view === 'chat') bodyHtml = renderChat();
  else if (appState.view === 'board') bodyHtml = renderBoard();
  else if (appState.view === 'saved') bodyHtml = renderSaved();
  else if (appState.view === 'news') bodyHtml = renderNews();
  else if (appState.view === 'holidays') bodyHtml = renderHolidays();
  else if (appState.view === 'settings') bodyHtml = renderSettings();
  else bodyHtml = renderNewMonth();

  root.innerHTML = shell(bodyHtml);
}

// ============================================================================
// Caption Lookup & Synchronization Helpers
// ============================================================================
function listForSource(source) {
  if (source === 'board') return appState.boardCaptions;
  if (source === 'saved') return appState.libraryCaptions;
  return appState.generatedDrafts;
}

function upsertCaptionLocally(updated) {
  const syncList = (arr) => {
    const idx = arr.findIndex((x) => x.id === updated.id);
    if (idx >= 0) arr[idx] = updated;
  };
  syncList(appState.boardCaptions);
  syncList(appState.libraryCaptions);
  syncList(appState.generatedDrafts);
}

function validProfileDraft() {
  const d = appState.profileDraft;
  return (
    d.name.trim().length >= 2 &&
    d.location.trim().length >= 2 &&
    Boolean(d.industry) &&
    d.voices.length > 0 &&
    d.platforms.length > 0
  );
}

// ============================================================================
// Event Handlers (Clicks, Inputs, Changes, Submits)
// ============================================================================
document.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-action]');
  if (!b) return;
  const parts = b.dataset.action.split(':');
  const action = parts[0];

  try {
    if (action === 'go') {
      return go(parts[1]);
    }
    if (action === 'new') {
      return go('new');
    }
    if (action === 'month') {
      setActiveMonth(parts[1]);
      if (document.body.dataset.view !== 'chat') {
        location.href = 'chat.html';
        return;
      }
      appState.loading = true;
      render();
      await loadSessionsAndConversation(parts[1]);
      await loadBoardCaptions();
      appState.loading = false;
      render();
      return;
    }
    if (action === 'createMonth') {
      const val = $('#new-month')?.value;
      if (!val) return toast('Choose a month.');
      appState.busy = true;
      render();
      const { year, month } = parseYearMonth(val);
      await apiFetch('/api/conversations', {
        method: 'POST',
        body: JSON.stringify({ year, month }),
      });
      setActiveMonth(val);
      location.href = 'chat.html';
      return;
    }
    if (action === 'holidayOffer') {
      const choice = parts[1];
      const { year, month } = parseYearMonth(appState.activeMonth);
      appState.busy = true;
      render();
      const res = await apiFetch(`/api/conversations/${year}/${month}/holiday-offer`, {
        method: 'POST',
        body: JSON.stringify({ action: choice }),
      });
      appState.conversation = res.conversation;
      appState.busy = false;
      if (choice === 'accept') {
        location.href = 'month-observances.html';
        return;
      }
      render();
      return;
    }
    if (action === 'edit') {
      appState.editingId = parts[1];
      render();
      return;
    }
    if (action === 'cancelEdit') {
      appState.editingId = null;
      render();
      return;
    }
    if (action === 'toggleHistory') {
      appState.historyOpenId = appState.historyOpenId === parts[1] ? null : parts[1];
      render();
      return;
    }
    if (action === 'editSave') {
      const source = parts[1];
      const capId = parts[2];
      const newText = $('#edit-text')?.value?.trim();
      if (!newText) return toast('Caption cannot be empty.');
      appState.busy = true;
      render();
      const updated = await apiFetch(`/api/captions/${encodeURIComponent(capId)}/revise`, {
        method: 'POST',
        body: JSON.stringify({ new_text: newText, note: 'Manual edit' }),
      });
      upsertCaptionLocally(updated);
      appState.editingId = null;
      appState.busy = false;
      toast('Saved revision (returned to Draft).');
      render();
      return;
    }
    if (action === 'restore') {
      const capId = parts[2];
      const ver = Number(parts[3]);
      appState.busy = true;
      render();
      const restored = await apiFetch(`/api/captions/${encodeURIComponent(capId)}/restore/${ver}`, {
        method: 'POST',
      });
      upsertCaptionLocally(restored);
      appState.busy = false;
      toast(`Restored version ${ver}.`);
      render();
      return;
    }
    if (action === 'copy') {
      const source = parts[1];
      const capId = parts[2];
      const cap = listForSource(source).find((x) => x.id === capId);
      if (cap) {
        try {
          await navigator.clipboard.writeText(captionBodyWithTags(cap));
          toast('Caption copied.');
        } catch {
          toast('Clipboard unavailable. Select and copy the caption.');
        }
      }
      return;
    }
    if (action === 'approve') {
      const source = parts[1];
      const capId = parts[2];
      const cap = listForSource(source).find((x) => x.id === capId);
      if (!cap) return;
      const nextStatus = displayStatus(cap.status) === 'Approved' ? 'draft' : 'approved';
      const updated = await apiFetch(`/api/captions/${encodeURIComponent(capId)}/status`, {
        method: 'POST',
        body: JSON.stringify({ status: nextStatus }),
      });
      upsertCaptionLocally(updated);
      toast(nextStatus === 'approved' ? 'Caption approved.' : 'Returned to draft.');
      render();
      return;
    }
    if (action === 'save') {
      const capId = parts[2];
      const updated = await apiFetch(`/api/captions/${encodeURIComponent(capId)}/save`, {
        method: 'POST',
      });
      upsertCaptionLocally(updated);
      toast('Saved to library.');
      render();
      return;
    }
    if (action === 'add') {
      const capId = parts[2];
      const updated = await apiFetch(`/api/captions/${encodeURIComponent(capId)}/add-to-board`, {
        method: 'POST',
        body: JSON.stringify({}),
      });
      upsertCaptionLocally(updated);
      toast('Added to Strategy Board.');
      render();
      return;
    }
    if (action === 'duplicate') {
      const capId = parts[2];
      const dup = await apiFetch(`/api/captions/${encodeURIComponent(capId)}/duplicate`, {
        method: 'POST',
      });
      appState.libraryCaptions.unshift(dup);
      toast('Caption duplicated.');
      render();
      return;
    }
    if (action === 'delete') {
      const capId = parts[2];
      if (!confirm('Delete this saved caption?')) return;
      await apiFetch(`/api/captions/${encodeURIComponent(capId)}`, { method: 'DELETE' });
      appState.libraryCaptions = appState.libraryCaptions.filter((x) => x.id !== capId);
      toast('Deleted from saved captions.');
      render();
      return;
    }
    if (action === 'newsStatus') {
      const artId = parts[1];
      const nextStatus = parts[2];
      appState.busy = true;
      render();
      const res = await apiFetch(`/api/news/${encodeURIComponent(artId)}/status`, {
        method: 'POST',
        body: JSON.stringify({ status: nextStatus }),
      });
      const idx = appState.newsArticles.findIndex((a) => a.id === artId);
      if (idx >= 0 && res.article) appState.newsArticles[idx] = res.article;
      appState.busy = false;
      render();
      return;
    }
    if (action === 'newsGenerate') {
      const artId = parts[1];
      const pltEl = $(`#news-platform-${CSS.escape(artId)}`);
      const platform = pltEl ? pltEl.value : 'LinkedIn';
      const { year, month } = parseYearMonth(appState.activeMonth);
      appState.busy = true;
      render();
      const res = await apiFetch(`/api/news/${encodeURIComponent(artId)}/select-platforms`, {
        method: 'POST',
        body: JSON.stringify({ platforms: [platform], add_to_board: false, year, month }),
      });
      if (Array.isArray(res.created_captions)) {
        appState.generatedDrafts.push(...res.created_captions);
      }
      appState.busy = false;
      toast('Generated draft caption. Add to Strategy Board when ready.');
      render();
      return;
    }
    if (action === 'clearHolidays') {
      appState.selectedObservances = [];
      render();
      return;
    }
    if (action === 'generateHolidays') {
      if (!appState.selectedObservances.length || !appState.selectedPlatforms.length) {
        return toast('Select observances and platforms.');
      }
      const { year, month } = parseYearMonth(appState.activeMonth);
      const selectedObjs = (appState.observancesData?.observances || []).filter((o) =>
        appState.selectedObservances.includes(o.name)
      );
      appState.busy = true;
      render();
      const res = await apiFetch('/api/observances/generate', {
        method: 'POST',
        body: JSON.stringify({
          year,
          month,
          observances: selectedObjs.map((o) => ({
            name: o.name,
            day: o.day,
            date_str: o.date_str,
            category: o.category,
            description: o.description,
          })),
          platforms: appState.selectedPlatforms,
        }),
      });
      appState.generatedDrafts = Array.isArray(res.captions) ? res.captions : [];
      appState.busy = false;
      toast(`Generated ${appState.generatedDrafts.length} observance draft(s).`);
      render();
      return;
    }
    if (action === 'settings') {
      appState.settingsTab = Number(parts[1]);
      render();
      return;
    }
    if (action === 'discard') {
      appState.profileDraft = profileToDraft(appState.profile);
      toast('Changes discarded.');
      render();
      return;
    }
    if (action === 'saveProfile') {
      if (!validProfileDraft()) {
        return toast('Complete required business details, brand voice, and platforms.');
      }
      const d = appState.profileDraft;
      appState.busy = true;
      render();
      const updated = await apiFetch('/api/business/profile', {
        method: 'PUT',
        body: JSON.stringify({
          business_name: d.name.trim(),
          industry: industryValue(d.industry),
          business_location: d.location.trim(),
          website: d.website.trim(),
          business_description: d.description.trim(),
          brand_voices: d.voices,
          custom_instructions: d.custom.trim(),
          target_audience: d.audience.trim(),
          preferred_platforms: d.platforms,
          social_goals: d.goals,
        }),
      });
      appState.profile = updated;
      appState.profileDraft = profileToDraft(updated);
      appState.busy = false;
      toast('Saved profile preferences.');
      render();
      return;
    }
    if (action === 'google') {
      await handleGoogleSignIn();
      return;
    }
    if (action === 'launchDemo') {
      await startIsolatedDemo();
      return;
    }
    if (action === 'backStep') {
      appState.onboardingStep = Math.max(0, appState.onboardingStep - 1);
      render();
      return;
    }
    if (action === 'nextStep') {
      const d = appState.profileDraft;
      const step = appState.onboardingStep;
      if (
        (step === 0 && (d.name.trim().length < 2 || d.location.trim().length < 2)) ||
        (step === 1 && !d.voices.length) ||
        (step === 2 && !d.platforms.length)
      ) {
        return toast('Complete required fields.');
      }

      const isFinal = step === 3;
      if (appState.token) {
        appState.busy = true;
        render();
        const res = await apiFetch('/api/business/onboarding', {
          method: 'POST',
          body: JSON.stringify({
            business_name: d.name.trim(),
            industry: industryValue(d.industry),
            business_location: d.location.trim(),
            website: d.website.trim(),
            business_description: d.description.trim(),
            brand_voices: d.voices,
            custom_instructions: d.custom.trim(),
            target_audience: d.audience.trim(),
            preferred_platforms: d.platforms,
            social_goals: d.goals,
            step: isFinal ? 4 : step + 1,
            complete: isFinal,
          }),
        });
        appState.profile = res.profile;
        appState.onboardingCompleted = !!res.onboarding_completed;
        appState.busy = false;
      }

      if (isFinal) {
        appState.view = 'welcome';
        setActiveMonth(nowYearMonth());
      } else {
        appState.onboardingStep = step + 1;
      }
      render();
      return;
    }
    if (action === 'startFirstStrategy') {
      location.href = 'chat.html';
      return;
    }
    if (action === 'signout') {
      try {
        if (appState.token) {
          await apiFetch('/api/auth/logout', { method: 'POST' });
        }
        if (window.firebase?.apps?.length) {
          await window.firebase.auth().signOut();
        }
      } catch {
        // Ignore signout network errors
      }
      setSessionAuth(null, 'demo');
      sessionStorage.removeItem(ACTIVE_MONTH_KEY);
      location.href = 'signin.html';
      return;
    }
  } catch (err) {
    appState.busy = false;
    toast(err.message || 'Something went wrong.');
    render();
  }
});

document.addEventListener('input', (e) => {
  const t = e.target;
  if (t.dataset.field) {
    appState.profileDraft[t.dataset.field] = t.value;
  }
  if (t.id === 'search') {
    appState.search = t.value;
    const pos = t.selectionStart;
    render();
    const inputEl = $('#search');
    if (inputEl) {
      inputEl.focus();
      inputEl.setSelectionRange(pos, pos);
    }
  }
});

document.addEventListener('change', (e) => {
  const t = e.target;
  if (t.dataset.field) {
    appState.profileDraft[t.dataset.field] = t.value;
  }
  if (t.dataset.choice) {
    const k = t.dataset.choice;
    appState.profileDraft[k] = t.checked
      ? [...new Set([...appState.profileDraft[k], t.value])]
      : appState.profileDraft[k].filter((x) => x !== t.value);
  }
  if (t.dataset.holiday) {
    const name = t.dataset.holiday;
    appState.selectedObservances = t.checked
      ? [...new Set([...appState.selectedObservances, name])]
      : appState.selectedObservances.filter((x) => x !== name);
  }
  if (t.dataset.platform) {
    const plt = t.dataset.platform;
    appState.selectedPlatforms = t.checked
      ? [...new Set([...appState.selectedPlatforms, plt])]
      : appState.selectedPlatforms.filter((x) => x !== plt);
  }
  if (['filter', 'platformFilter', 'monthFilter', 'statusFilter'].includes(t.id)) {
    if (t.id === 'filter') appState.filter = t.value;
    if (t.id === 'platformFilter') appState.platformFilter = t.value;
    if (t.id === 'monthFilter') appState.monthFilter = t.value;
    if (t.id === 'statusFilter') appState.statusFilter = t.value;
    render();
  }
});

document.addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = e.target;

  try {
    if (form.id === 'chat-form') {
      const msgEl = $('#message');
      const text = msgEl ? msgEl.value.trim() : '';
      if (!text || appState.busy) return;
      const { year, month } = parseYearMonth(appState.activeMonth);

      if (!appState.conversation) {
        appState.conversation = { messages: [], holiday_offer_pending: false };
      }
      appState.conversation.messages.push({ role: 'user', content: text });
      appState.busy = true;
      render();

      const res = await apiFetch('/api/chat/message', {
        method: 'POST',
        body: JSON.stringify({ message: text, year, month }),
      });

      if (res.action === 'open_holidays') {
        location.href = 'month-observances.html';
        return;
      }

      if (res.message) {
        appState.conversation.messages.push(res.message);
      }
      appState.conversation.holiday_offer_pending = Boolean(res.holiday_offer);
      await loadBoardCaptions();
      appState.busy = false;
      render();
      return;
    }

    if (form.id === 'news-form') {
      const topic = $('#topic')?.value?.trim() || null;
      appState.busy = true;
      render();
      const res = await apiFetch('/api/news/discover', {
        method: 'POST',
        body: JSON.stringify({ topic, max_results: 4 }),
      });
      appState.newsArticles = Array.isArray(res.articles) ? res.articles : [];
      appState.busy = false;
      toast(`Found ${res.count || 0} verified industry article(s).`);
      render();
      return;
    }

    if (form.id === 'beta-form') {
      const email = $('#beta-email')?.value?.trim() || '';
      if (!email) return toast('Enter an email address.');
      appState.busy = true;
      render();
      const res = await apiFetch('/api/beta/request', {
        method: 'POST',
        noAuth: true,
        body: JSON.stringify({ email }),
      });
      sessionStorage.setItem('soco-beta-email', email);
      appState.waitlistEmail = email;
      appState.waitlistMessage = res.message || 'Your beta request has been saved.';
      appState.view = 'pending';
      appState.busy = false;
      render();
      return;
    }

    if (form.id === 'email-login-form') {
      const email = $('#login-email')?.value?.trim() || '';
      const password = $('#login-password')?.value || '';
      appState.busy = true;
      appState.authNotice = '';
      render();
      const res = await apiFetch('/api/auth/login', {
        method: 'POST',
        noAuth: true,
        body: JSON.stringify({ email, password }),
      });
      setSessionAuth(res.token, 'authenticated');
      appState.user = res.user;
      appState.profile = res.profile;
      const done = Boolean(res.profile && res.profile.onboarding_completed !== false);
      location.href = done ? 'chat.html' : 'onboarding.html';
      return;
    }

    if (form.id === 'invite-register-form') {
      const invitation_code = $('#reg-code')?.value?.trim() || '';
      const email = $('#reg-email')?.value?.trim() || '';
      const password = $('#reg-password')?.value || '';
      const business_name = $('#reg-biz')?.value?.trim() || '';
      const industry = $('#reg-industry')?.value || INDUSTRIES[0].value;
      const business_location = $('#reg-location')?.value?.trim() || '';
      const business_description = $('#reg-desc')?.value?.trim() || '';
      appState.busy = true;
      appState.authNotice = '';
      render();
      const res = await apiFetch('/api/auth/register', {
        method: 'POST',
        noAuth: true,
        body: JSON.stringify({
          invitation_code,
          email,
          password,
          business_name,
          industry,
          business_location,
          business_description,
          preferred_platforms: [...PLATFORMS],
        }),
      });
      setSessionAuth(res.token, 'authenticated');
      appState.user = res.user;
      appState.profile = res.profile;
      location.href = 'chat.html';
      return;
    }
  } catch (err) {
    appState.busy = false;
    toast(err.message || 'Request failed.');
    render();
  }
});

bootstrap();
