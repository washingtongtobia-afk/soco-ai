/**
 * SoCo AI Social Media Strategist — Frontend Application Logic
 * Modern, clean white SaaS platform with playful, bold accents.
 *
 * Enforces:
 * 1. Single-use invitation beta access & instant functional demo testing mode.
 * 2. One-time onboarding — returning businesses never repeat industry or profile setup.
 * 3. Continuous monthly conversations — auto-greeting on new month without re-onboarding.
 * 4. Human-in-the-loop draft safeguard — no auto-posting.
 * 5. Multi-tenant isolation through Bearer token auth.
 * 6. Responsive 9-industry dynamic preview showcase.
 * 7. Unified Monthly Strategy Board with live review progress and bulk approvals.
 * 8. Modal-based News Platform Selection with explicit review.
 */

// ============================================================================
// 1. Application State & Storage
// ============================================================================
const state = {
  token: localStorage.getItem('soco_token') || null,
  user: null,
  profile: null,
  currentConversation: null,
  history: [],
  captions: [],
  news: [],
  notifications: [],
  unreadNotifsCount: 0,
  selectedIndustry: 'construction_civil_engineering',
  activeBoardWeek: 'all', // 'all' | '1' | '2' | '3' | '4' | '5'
  activeView: 'chat', // 'chat' | 'board' | 'captions' | 'news'
};

// ============================================================================
// 2. 9 Supported Industry Showcase Metadata
// ============================================================================
const INDUSTRY_SHOWCASE_DATA = {
  construction_civil_engineering: {
    title: 'Construction / Civil Engineering',
    bizName: 'Skyline Civil Constructors',
    subtext: "Tell me about upcoming project milestones, equipment arrivals, or team wins, and I'll build your monthly drafts.",
    observances: ['🏗️ Careers in Construction Month (Oct 1-31)', '👷 World Architecture Day (Oct 5)'],
    userMsg: 'We poured foundation on the Midtown bridge project this week and welcomed 3 new civil project engineers.',
    socoReply: '🚀 Excellent milestones! I drafted <strong>3 tailored post concepts</strong> celebrating team growth and highlighting structural safety standards.',
    icon: '🏗️',
    badge: 'Infrastructure & Heavy Civil',
    tone: 'Professional, confident, and informative',
    desc: 'Highlight job site progress, structural safety culture, infrastructure bid wins, and engineering innovation with an authoritative, practical voice.',
    features: [
      'Safety culture & OSHA compliance spotlights',
      'Project milestones & public bid awards',
      'Drone surveying & BIM innovations',
      'Subcontractor & skilled trade appreciation',
    ],
    post: {
      platform: 'LinkedIn',
      date: 'Week 1 • Engineering Milestone & Team Spotlight',
      body: 'Excited to report foundation pour complete on the Midtown Bridge project! With 3 new civil project engineers on site, our team continues to build the infrastructure Atlanta relies on every day with safety first.',
      tags: '#CivilEngineering #Infrastructure #AtlantaConstruction #WorkplaceSafety',
    },
    demoBtnText: '⚡ Launch Construction Interactive Demo',
  },
  nonprofit: {
    title: 'Nonprofit & Philanthropy',
    bizName: 'HopeWorks Global Community',
    subtext: "Tell me about your donor drives, volunteer rallies, or verified community impact milestones.",
    observances: ['🌍 World Food Day (Oct 16)', '🤝 Global Diversity Awareness Month (Oct 1-31)'],
    userMsg: 'Our clean water mobile pantry reached 380 local families this weekend, and our annual matching gala tickets launch Tuesday.',
    socoReply: '🌟 Tremendous impact! I drafted <strong>3 donor-inspiring posts</strong> spotlighting volunteer drivers and opening matching campaign contributions.',
    icon: '🤝',
    badge: 'Community Impact & Mission-Driven',
    tone: 'Compassionate, urgent, and community-centered',
    desc: 'Inspire donors and rally volunteers with moving beneficiary impact stories, transparent fund utilization metrics, and seasonal matching campaign drives.',
    features: [
      'Beneficiary stories & verified impact metrics',
      'Volunteer highlights & community drives',
      'Matching gift & giving season urgency',
      'Corporate partner acknowledgments',
    ],
    post: {
      platform: 'Instagram',
      date: 'Week 1 • Community Impact Spotlight',
      body: 'Because of your generous support, 380 local families received warm meals and fresh groceries this weekend! Swipe to see how volunteer drivers packed our mobile pantry van. Tap the link in bio to help us reach our $5,000 monthly matching goal.',
      tags: '#NonprofitWork #CommunityCare #EndHunger #MakeADifference',
    },
    demoBtnText: '⚡ Launch Nonprofit Interactive Demo',
  },
  restaurant: {
    title: 'Restaurant & Food Service / Café',
    bizName: 'Bella Cucina Bistro',
    subtext: "Tell me about seasonal menu additions, chef specials, weekend tastings, or patio celebrations.",
    observances: ['🍝 National Pasta Day (Oct 17)', '🍷 National Seafood Month (Oct 1-31)'],
    userMsg: "Fresh out of the wood-fired brick oven: our heirloom Margherita with cold-pressed olive oil, plus Friday wine tasting slots.",
    socoReply: '🔥 Mouthwatering updates! I drafted <strong>3 sensory-rich posts</strong> celebrating culinary craftsmanship, local basil harvest, and table reservations.',
    icon: '🍽️',
    badge: 'Sensory Dining & Local Foodie',
    tone: 'Friendly, engaging, and conversational',
    desc: 'Drive table bookings and foot traffic with mouth-watering specials, behind-the-scenes kitchen stories, local farm partners, and seasonal beverage pairings.',
    features: [
      'Chef specials & limited seasonal menus',
      'Behind-the-scenes prep & culinary stories',
      'Weekend brunch & happy hour callouts',
      'Customer review & foodie tag features',
    ],
    post: {
      platform: 'Instagram',
      date: 'Week 1 • Culinary Showcase & Special',
      body: "Fresh out of the wood-fired brick oven! 🔥 Tonight's heirloom Margherita is finished with cold-pressed olive oil and sweet basil harvested this morning. Grab a booth before the dough runs out! What's your must-have weekend slice?",
      tags: '#WoodFiredPizza #FoodieFavorites #AtlantaDining #FarmToTableEats',
    },
    demoBtnText: '⚡ Launch Restaurant Interactive Demo',
  },
  law_office: {
    title: 'Law Office & Legal Practice',
    bizName: 'Sterling & Partners Legal',
    subtext: "Tell me about regulatory changes, courtroom wins, client advisory seminars, or practice recognitions.",
    observances: ['⚖️ National Pro Bono Week (Oct 20-26)', '🔒 Cybersecurity Awareness Month (Oct 1-31)'],
    userMsg: 'New commercial leasing rate escalation statutes take effect in Georgia next month, and our senior partner was named Super Lawyer.',
    socoReply: '📜 Authoritative insight! I drafted <strong>3 high-trust thought leadership posts</strong> breaking down commercial tenant protective checkpoints.',
    icon: '⚖️',
    badge: 'Authority & Client Advocacy',
    tone: 'Professional, authoritative, and client-reassuring',
    desc: 'Demystify complex legal statutes, explain new client rights, summarize key appellate takeaways, and establish courtroom credibility.',
    features: [
      'Plain-English legal rights explainers',
      'Case study & verdict milestones',
      'Statute of limitations & compliance alerts',
      'Community advocacy & client testimonials',
    ],
    post: {
      platform: 'LinkedIn',
      date: 'Week 1 • Commercial Leasing Advisory',
      body: 'Did you know that in commercial lease agreements, an ambiguous escalation clause can trigger unexpected 15% rate increases? Before signing, review our three vital protective checkpoints every tenant operator should examine.',
      tags: '#BusinessLaw #CommercialLeasing #LegalAdvice #ContractReview',
    },
    demoBtnText: '⚡ Launch Law Office Interactive Demo',
  },
  real_estate: {
    title: 'Real Estate',
    bizName: 'Oakwood Luxury Realty',
    subtext: "Tell me about luxury listings, open houses, price adjustments, or neighborhood market statistics.",
    observances: ['🏡 National Community Planning Month (Oct 1-31)', '🗺️ World Habitat Day (Oct 5)'],
    userMsg: "Just listed a $1.8M estate in Oakwood Hills with an entertainer's chef kitchen, and hosting an open tour this Saturday 1-4 PM.",
    socoReply: '✨ Breathtaking listing! I drafted <strong>3 luxury narrative posts</strong> with walkthrough highlights, sunset patio imagery, and open house invitations.',
    icon: '🏡',
    badge: 'High-Ticket Visuals & Local Authority',
    tone: 'Professional, aspirational, and community-centered',
    desc: 'Elevate luxury listings, neighborhood spotlights, buyer and seller advice, and local market trends with polished, engaging social narratives.',
    features: [
      'New listing walkthroughs & photo carousels',
      'Neighborhood guides & local market stats',
      'First-time buyer & seller tips',
      'Open house schedules & client success stories',
    ],
    post: {
      platform: 'Instagram',
      date: 'Week 1 • Just Listed Walkthrough',
      body: "✨ Just listed in historic Oakwood Hills! 4 beds, 3 baths, and an entertainer's backyard built for sunset dinners. Swipe through the chef's kitchen, or join us this Saturday 1-4 PM for the open tour. What's your favorite detail?",
      tags: '#OakwoodHillsRealEstate #JustListed #DreamHomeFinder #AtlantaHomes',
    },
    demoBtnText: '⚡ Launch Real Estate Interactive Demo',
  },
  ecommerce_retail: {
    title: 'E-commerce / Retail',
    bizName: 'Modern Haven Apparel',
    subtext: "Tell me about new capsule drops, subscriber VIP promos, styling guides, or flash inventory updates.",
    observances: ['🛍️ National Handbag Day (Oct 10)', '🏷️ Get to Know Your Customers Day (Oct 15)'],
    userMsg: 'The Autumn Linen Capsule is officially here with European flax essentials, and small batch stock is 40% reserved.',
    socoReply: '🍂 High conversion momentum! I drafted <strong>3 urgency-focused shopping posts</strong> with styled day-to-night lookbooks and direct product tags.',
    icon: '🛍️',
    badge: 'Conversion-Focused & Seasonal',
    tone: 'Vibrant, trendy, and conversion-focused',
    desc: 'Convert browsers into loyal buyers with product drops, user-generated styling carousels, VIP flash sales, and behind-the-scenes design reveals.',
    features: [
      'New collection drops & unboxing reels',
      'Styling tips & customer look spotlights',
      'Limited-time promos & VIP flash deals',
      'Behind-the-scenes sourcing & craftsmanship',
    ],
    post: {
      platform: 'Instagram',
      date: 'Week 1 • Autumn Capsule Drop',
      body: 'The Autumn Capsule is officially here! 🍂 Crafted from sustainable European linen, designed to effortlessly take you from morning coffee to evening rooftop dinners. Tap the tag in bio to shop before small batch inventory sells out.',
      tags: '#CapsuleWardrobe #SustainableStyle #LinenEssentials #NewDrop',
    },
    demoBtnText: '⚡ Launch E-Commerce Interactive Demo',
  },
  beauty_salon: {
    title: 'Beauty / Salon',
    bizName: 'Luxe Glow Salon & Spa',
    subtext: "Tell me about color transformations, stylist schedule openings, skincare rituals, or product promotions.",
    observances: ['💇 National Hair Day (Oct 1)', '💆 National Aesthetician Day (Oct 15)'],
    userMsg: 'Master Stylist Elena just perfected a multi-dimensional honey balayage with Olaplex, with 2 appointment slots open next Thursday.',
    socoReply: '🍯 Gorgeous transformation! I drafted <strong>3 client-booking showcase posts</strong> featuring multi-slide before/after reels and booking reminders.',
    icon: '💇',
    badge: 'Visual Transformations & Self-Care',
    tone: 'Glamorous, welcoming, and confidence-boosting',
    desc: 'Showcase breathtaking hair, nail, and skincare transformations, self-care routines, stylist recommendations, and open appointment alerts.',
    features: [
      'Before & after hair and skin transformations',
      'At-home hair maintenance & stylist tips',
      'Self-care Sunday spa rituals',
      'Last-minute opening & booking reminders',
    ],
    post: {
      platform: 'Instagram',
      date: 'Week 1 • Transformation Spotlight',
      body: 'From brassy fade to sun-kissed honey balayage! 🍯 Master Stylist Elena spent 3 hours perfecting this multi-dimensional blend with Olaplex care. Swipe right to see the before! Two appointment slots open next Thursday—link in bio to claim.',
      tags: '#BalayageBlonde #SalonTransformation #AtlantaHairStylist #HealthyHair',
    },
    demoBtnText: '⚡ Launch Beauty & Salon Interactive Demo',
  },
  fitness_healthcare: {
    title: 'Fitness / Healthcare',
    bizName: 'Apex Performance & Health',
    subtext: "Tell me about training challenges, mobility clinics, member achievements, or physical therapy advice.",
    observances: ['🏋️ National Physical Therapy Month (Oct 1-31)', '🧠 World Mental Health Day (Oct 10)'],
    userMsg: "Form Check Friday trap-bar deadlift breakdown is live, plus Coach Marcus's hip mobility workshop begins tomorrow morning.",
    socoReply: '💪 Powerful guidance! I drafted <strong>3 high-retention coaching posts</strong> emphasizing spine safety, ground force mechanics, and class signups.',
    icon: '💪',
    badge: 'Evidence-Based & Motivational',
    tone: 'Empowering, motivational, and credible',
    desc: 'Inspire healthy habits, celebrate athlete milestones, provide injury-prevention guidance, and build an inclusive, supportive community.',
    features: [
      'Form check breakdowns & movement tips',
      'Client transformation & milestone celebrations',
      'Recovery, nutrition, and hydration facts',
      'Class schedule & workout challenge updates',
    ],
    post: {
      platform: 'Instagram',
      date: 'Week 1 • Form & Movement Guide',
      body: "Form check Friday! 🏋️‍♂️ When loading your trap-bar deadlift, focus on driving the floor away through your heels rather than pulling with your lower back. Your spine will thank you! Drop your personal best below or try Coach Marcus's mobility class tomorrow.",
      tags: '#StrengthTraining #FormCheckFriday #FitnessMotivation #MobilityWorkout',
    },
    demoBtnText: '⚡ Launch Fitness Interactive Demo',
  },
  education: {
    title: 'Education',
    bizName: 'Horizon STEM Academy',
    subtext: "Tell me about student project awards, open house tours, faculty research, or admissions timelines.",
    observances: ["📚 World Teachers' Day (Oct 5)", '🔬 National STEM/STEAM Day (Oct 8)'],
    userMsg: 'Our junior robotics rover team took 1st place in regional qualifiers, and virtual open house registrations open this Tuesday.',
    socoReply: '🎓 Inspiring achievement! I drafted <strong>3 community celebration posts</strong> honoring student innovation and guiding prospective parents.',
    icon: '🎓',
    badge: 'Academic Breakthroughs & Student Life',
    tone: 'Inspiring, knowledgeable, and encouraging',
    desc: 'Highlight academic achievements, campus culture, admissions deadlines, STEM projects, and lifelong learning success stories.',
    features: [
      'Student innovation & faculty research spotlights',
      'Admissions deadlines & financial aid tips',
      'Study strategies & career readiness workshops',
      'Alumni achievements & campus events',
    ],
    post: {
      platform: 'LinkedIn',
      date: 'Week 1 • Academic Excellence & Awards',
      body: 'Curiosity in action! 🔬 Our junior robotics team just qualified for regional finals with their autonomous rover built entirely in our lab. Huge congratulations to our student innovators! Learn how our hands-on STEM curriculum prepares future leaders—virtual open house this Tuesday.',
      tags: '#STEMEducation #StudentSuccess #RoboticsTeam #FutureEngineers #HigherEd',
    },
    demoBtnText: '⚡ Launch Education Interactive Demo',
  },
};

// ============================================================================
// 3. API Client Helpers
// ============================================================================
async function api(endpoint, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  if (state.token) {
    headers['Authorization'] = `Bearer ${state.token}`;
  }

  const config = {
    ...options,
    headers,
  };

  try {
    const res = await fetch(`/api${endpoint}`, config);
    if (res.status === 401) {
      console.warn('Unauthorized request to', endpoint);
      if (state.token) {
        logoutUser(false);
        showToast('Session expired. Please sign in again.', 'warning');
      }
      throw new Error('Authentication required');
    }

    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const errorMsg = data.detail || data.message || `Request failed (${res.status})`;
      throw new Error(errorMsg);
    }
    return data;
  } catch (err) {
    console.error(`API Error [${endpoint}]:`, err);
    throw err;
  }
}

// ============================================================================
// 4. UI Helpers: Toasts, Modals, Escaping
// ============================================================================
function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast-item toast-${type}`;
  
  const iconMap = {
    success: '✅',
    warning: '⚠️',
    error: '❌',
    info: '✨',
  };
  
  toast.innerHTML = `
    <span class="toast-icon">${iconMap[type] || '✨'}</span>
    <span class="toast-msg">${escapeHtml(message)}</span>
    <button class="toast-close" aria-label="Close">×</button>
  `;

  toast.querySelector('.toast-close').addEventListener('click', () => {
    toast.remove();
  });

  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add('fade-out');
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function formatMarkdown(text) {
  if (!text) return '';
  let formatted = escapeHtml(text);
  formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
  formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
  formatted = formatted.replace(/\n\n/g, '<br><br>');
  formatted = formatted.replace(/\n• (.*?)/g, '<br>• $1');
  formatted = formatted.replace(/\n- (.*?)/g, '<br>• $1');
  return formatted;
}

function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove('hidden');
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add('hidden');
}

// ============================================================================
// 5. Dynamic Industry Showcase Controller
// ============================================================================
function updateIndustryShowcase(industryKey) {
  const data = INDUSTRY_SHOWCASE_DATA[industryKey] || INDUSTRY_SHOWCASE_DATA.construction_civil_engineering;
  state.selectedIndustry = industryKey;

  // Illustrated Mockup Left Column Bindings
  const bizEl = document.getElementById('demo-biz-name');
  if (bizEl) bizEl.textContent = data.bizName || 'Skyline Civil Constructors';

  const subEl = document.getElementById('demo-subtext');
  if (subEl) subEl.textContent = data.subtext || "Tell me about upcoming project milestones, equipment arrivals, or team wins, and I'll build your monthly drafts.";

  const obsBox = document.getElementById('demo-obs-chips');
  if (obsBox && data.observances) {
    obsBox.innerHTML = data.observances
      .map(o => `<span class="demo-obs-chip">${escapeHtml(o)}</span>`)
      .join('');
  }

  const userMsgEl = document.getElementById('demo-user-msg');
  if (userMsgEl) userMsgEl.textContent = data.userMsg || data.post.body;

  const replyEl = document.getElementById('demo-soco-reply');
  if (replyEl) replyEl.innerHTML = data.socoReply || `🚀 Excellent milestones! I drafted <strong>3 tailored post concepts</strong> celebrating team growth and highlighting structural safety standards.`;

  // Sample Post elements (used in both desktop mockup & mobile preview)
  const platEl = document.getElementById('showcase-post-platform');
  if (platEl) {
    platEl.textContent = data.post.platform;
    platEl.className = `platform-chip chip-${data.post.platform.toLowerCase()}`;
  }

  const dateEl = document.getElementById('showcase-post-date');
  if (dateEl) dateEl.textContent = data.post.date;

  const bodyEl = document.getElementById('showcase-post-body');
  if (bodyEl) bodyEl.textContent = `"${data.post.body}"`;

  const tagsEl = document.getElementById('showcase-post-tags');
  if (tagsEl) tagsEl.textContent = data.post.tags;

  // Mobile preview card
  const mobPlat = document.getElementById('mob-post-platform');
  if (mobPlat) {
    mobPlat.textContent = data.post.platform;
    mobPlat.className = `platform-chip chip-${data.post.platform.toLowerCase()}`;
  }
  const mobDate = document.getElementById('mob-post-date');
  if (mobDate) mobDate.textContent = data.post.date;
  const mobBody = document.getElementById('mob-post-body');
  if (mobBody) mobBody.textContent = `"${data.post.body}"`;

  // Demo CTA Button
  const demoBtn = document.getElementById('btn-showcase-demo');
  if (demoBtn) {
    demoBtn.dataset.industry = industryKey;
    demoBtn.textContent = data.demoBtnText;
  }

  // Sync Dropdown Select
  const sel = document.getElementById('homepage-industry-select');
  if (sel && sel.value !== industryKey) {
    sel.value = industryKey;
  }

  // Sync Chips Active State (if chips are present)
  document.querySelectorAll('.ind-chip-btn').forEach(btn => {
    const isTarget = btn.dataset.industry === industryKey;
    btn.classList.toggle('active', isTarget);
    btn.setAttribute('aria-selected', isTarget ? 'true' : 'false');
  });

  // Legacy & test compatibility elements
  const iconEl = document.getElementById('showcase-icon');
  if (iconEl) iconEl.textContent = data.icon;

  const titleEl = document.getElementById('showcase-title');
  if (titleEl) titleEl.textContent = data.title;

  const badgeEl = document.getElementById('showcase-badge');
  if (badgeEl) badgeEl.textContent = data.badge;

  const toneEl = document.getElementById('showcase-tone');
  if (toneEl) toneEl.textContent = `Tone: ${data.tone}`;

  const descEl = document.getElementById('showcase-desc');
  if (descEl) descEl.textContent = data.desc;

  const featEl = document.getElementById('showcase-features');
  if (featEl) {
    featEl.innerHTML = data.features
      .map(f => `<li><span class="check-icon">✓</span> ${escapeHtml(f)}</li>`)
      .join('');
  }
}

// ============================================================================
// 6. Authentication, Profile & Demo Flow
// ============================================================================
async function initApp() {
  bindEvents();
  updateIndustryShowcase('construction_civil_engineering');
  
  if (state.token) {
    try {
      await fetchBusinessProfile();
      await enterWorkspace();
      return;
    } catch (err) {
      console.warn('Failed to resume authenticated session:', err);
      logoutUser(false);
    }
  }

  showLandingView();
}

function showLandingView() {
  document.getElementById('landing-view')?.classList.remove('hidden');
  document.getElementById('workspace-view')?.classList.add('hidden');
  document.getElementById('nav-unauth-actions')?.classList.remove('hidden');
  document.getElementById('nav-auth-actions')?.classList.add('hidden');
  document.getElementById('notif-bell')?.classList.add('hidden');
}

async function fetchBusinessProfile() {
  const profile = await api('/business/profile');
  state.profile = profile;
  return profile;
}

async function enterWorkspace() {
  if (!state.profile) {
    await fetchBusinessProfile();
  }

  document.getElementById('landing-view')?.classList.add('hidden');
  document.getElementById('workspace-view')?.classList.remove('hidden');
  document.getElementById('nav-unauth-actions')?.classList.add('hidden');
  document.getElementById('nav-auth-actions')?.classList.remove('hidden');
  document.getElementById('notif-bell')?.classList.remove('hidden');

  const p = state.profile;
  const industryDisplay = formatIndustryName(p.industry);

  // Top nav
  const navBiz = document.getElementById('nav-biz-name');
  if (navBiz) navBiz.textContent = p.business_name;
  const navInd = document.getElementById('nav-biz-industry');
  if (navInd) navInd.textContent = industryDisplay;

  // Sidebar
  const sideBiz = document.getElementById('sidebar-biz-name');
  if (sideBiz) sideBiz.textContent = p.business_name;
  const sideInd = document.getElementById('sidebar-biz-industry');
  if (sideInd) sideInd.textContent = industryDisplay;
  const sideLoc = document.getElementById('sidebar-biz-location');
  if (sideLoc) sideLoc.textContent = p.business_location;
  const sideVoice = document.getElementById('sidebar-biz-voice');
  if (sideVoice) sideVoice.textContent = p.brand_voice_summary || `${p.tone} tone for ${industryDisplay}.`;

  renderHeaderPlatforms(p.preferred_platforms || []);

  await Promise.all([
    loadCurrentConversation(),
    loadConversationHistory(),
    loadNotifications(),
    loadCaptions(),
    loadNews(),
  ]);
}

function renderHeaderPlatforms(platforms) {
  const container = document.getElementById('header-platform-chips');
  if (!container) return;
  container.innerHTML = platforms
    .map(pl => {
      const cls = pl.toLowerCase() === 'linkedin' ? 'tag-linkedin' : pl.toLowerCase() === 'instagram' ? 'tag-instagram' : '';
      return `<span class="platform-tag ${cls}">${escapeHtml(pl)}</span>`;
    })
    .join('');
}

function formatIndustryName(raw) {
  const map = {
    construction_civil_engineering: 'Construction & Civil Eng',
    nonprofit: 'Nonprofit & Philanthropy',
    restaurant: 'Restaurant / Café',
    law_office: 'Law Office & Legal',
    real_estate: 'Real Estate & Property',
    ecommerce_retail: 'E-Commerce & Retail',
    beauty_salon: 'Beauty / Salon & Spa',
    fitness_healthcare: 'Fitness & Healthcare',
    education: 'Education & Learning',
  };
  return map[raw] || raw;
}

function logoutUser(notify = true) {
  if (state.token) {
    api('/auth/logout', { method: 'POST' }).catch(() => {});
  }
  localStorage.removeItem('soco_token');
  state.token = null;
  state.user = null;
  state.profile = null;
  state.currentConversation = null;
  state.history = [];
  state.captions = [];
  state.news = [];
  state.notifications = [];

  showLandingView();
  if (notify) {
    showToast('Signed out successfully.', 'info');
  }
}

async function launchDemoWorkspace(industry = 'construction_civil_engineering') {
  try {
    showToast('Provisioning instant demo workspace...', 'info');
    const res = await api('/auth/demo-login', {
      method: 'POST',
      body: JSON.stringify({ industry }),
    });

    state.token = res.token;
    localStorage.setItem('soco_token', res.token);
    state.user = res.user;
    state.profile = res.profile;

    closeModal('demo-modal');
    closeModal('auth-modal');

    showToast(res.message || '⚡ Welcome to the SoCo Demo Workspace!', 'success');
    await enterWorkspace();
  } catch (err) {
    showToast(`Demo launch failed: ${err.message}`, 'error');
  }
}

// ============================================================================
// 7. Conversation & Chat Stream
// ============================================================================
async function loadCurrentConversation() {
  try {
    const conv = await api('/conversations/current');
    state.currentConversation = conv;

    const titleEl = document.getElementById('chat-month-title');
    if (titleEl) {
      titleEl.textContent = `${conv.month_name} ${conv.year} Strategy Session`;
    }

    const boardTitleEl = document.getElementById('board-month-title');
    if (boardTitleEl) {
      boardTitleEl.textContent = `${conv.month_name} ${conv.year} Strategy Board`;
    }

    renderChatMessages(conv.messages || []);
    scrollToBottom();
  } catch (err) {
    showToast(`Could not load conversation: ${err.message}`, 'error');
  }
}

async function loadConversationHistory() {
  try {
    const hist = await api('/conversations/history');
    state.history = hist;
    renderMonthsNav(hist);
  } catch (err) {
    console.warn('Failed to load conversation history:', err);
  }
}

function renderMonthsNav(history) {
  const nav = document.getElementById('months-nav-list');
  if (!nav) return;

  if (!history || history.length === 0) {
    nav.innerHTML = '<div class="empty-hint">No past sessions</div>';
    return;
  }

  const currentConvId = state.currentConversation?.id;

  nav.innerHTML = history.map(item => {
    const isActive = item.id === currentConvId ? 'active' : '';
    return `
      <button class="month-nav-btn ${isActive}" data-year="${item.year}" data-month="${item.month}">
        <span class="month-name">📅 ${escapeHtml(item.month_name)} ${item.year}</span>
        <span class="month-badge">${item.message_count} msgs</span>
      </button>
    `;
  }).join('');

  nav.querySelectorAll('.month-nav-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
      const year = btn.dataset.year;
      const month = btn.dataset.month;
      await switchMonthConversation(year, month);
    });
  });
}

async function switchMonthConversation(year, month) {
  try {
    const conv = await api(`/conversations/${year}/${month}`);
    state.currentConversation = conv;
    
    const titleEl = document.getElementById('chat-month-title');
    if (titleEl) {
      titleEl.textContent = `${conv.month_name} ${conv.year} Strategy Session`;
    }

    const boardTitleEl = document.getElementById('board-month-title');
    if (boardTitleEl) {
      boardTitleEl.textContent = `${conv.month_name} ${conv.year} Strategy Board`;
    }

    renderMonthsNav(state.history);
    renderChatMessages(conv.messages || []);
    scrollToBottom();
    switchToView('chat');
    showToast(`Loaded ${conv.month_name} ${conv.year} conversation.`, 'info');
  } catch (err) {
    showToast(`Error switching month: ${err.message}`, 'error');
  }
}

function renderChatMessages(messages) {
  const stream = document.getElementById('chat-messages-stream');
  if (!stream) return;

  stream.innerHTML = '';

  if (!messages || messages.length === 0) {
    stream.innerHTML = `
      <div class="empty-stream-notice">
        <div class="spark-icon">✨</div>
        <h3>Begin your monthly strategy conversation</h3>
        <p>Tell SoCo what milestones, promotions, or business highlights you have coming up this month.</p>
      </div>
    `;
    return;
  }

  messages.forEach(msg => {
    const msgEl = createMessageElement(msg);
    stream.appendChild(msgEl);
  });
}

function createMessageElement(msg) {
  const wrapper = document.createElement('div');
  const isModel = msg.role === 'model';
  wrapper.className = `chat-msg-row ${isModel ? 'msg-model' : 'msg-user'}`;

  const avatar = isModel
    ? `<div class="preview-avatar soco-avatar">SoCo</div>`
    : `<div class="preview-avatar user-avatar">You</div>`;

  let cardHtml = '';
  if (msg.card_type === 'observances' && msg.card_data) {
    cardHtml = renderObservancesCard(msg.card_data);
  } else if (msg.card_type === 'captions' && msg.card_data) {
    cardHtml = renderCaptionsCard(msg.card_data);
  } else if (msg.card_type === 'news' && msg.card_data) {
    cardHtml = renderNewsCard(msg.card_data);
  }

  wrapper.innerHTML = `
    ${avatar}
    <div class="msg-bubble-wrap">
      <div class="msg-bubble">
        <div class="msg-content">${formatMarkdown(msg.content)}</div>
        ${cardHtml}
      </div>
      <span class="msg-timestamp">${formatTime(msg.created_at)}</span>
    </div>
  `;

  attachCardEvents(wrapper);
  return wrapper;
}

function renderObservancesCard(data) {
  const observances = data.observances || [];
  if (observances.length === 0) return '';

  const itemsHtml = observances.map(obs => `
    <div class="observance-badge-item">
      <span class="obs-icon">🎉</span>
      <div class="obs-text">
        <strong>${escapeHtml(obs.name)}</strong>
        <span class="obs-date">${obs.day ? `${data.month_name} ${obs.day}` : 'Month-long'}</span>
        <p class="obs-desc">${escapeHtml(obs.description || '')}</p>
      </div>
    </div>
  `).join('');

  return `
    <div class="rich-card observances-card">
      <div class="card-header-bar">
        <span class="card-title">🗓️ Key Observances & Themes for ${escapeHtml(data.month_name || '')} ${escapeHtml(data.year || '')}</span>
      </div>
      <div class="observances-grid">
        ${itemsHtml}
      </div>
      <div class="card-footer-tip">
        💡 <em>Ask SoCo to craft a post celebrating any of these observances!</em>
      </div>
    </div>
  `;
}

function renderCaptionsCard(data) {
  // 1. Single Caption or List of Standalone Captions
  if (data.captions && Array.isArray(data.captions) && data.captions.length > 0) {
    const count = data.captions.length;
    const capsHtml = data.captions.map(cap => renderSingleCaptionSnippet(cap)).join('');
    return `
      <div class="rich-card captions-plan-card single-caption-container">
        <div class="card-header-bar">
          <div class="plan-header-title">
            <span class="plan-badge">${count === 1 ? '✨ Caption Draft' : 'Draft Concepts'}</span>
            <strong>${count === 1 ? 'Generated Social Media Post' : `${count} Draft Captions`}</strong>
          </div>
          <span class="total-caps-count">${count === 1 ? '1 Post Draft' : `${count} Posts`}</span>
        </div>
        <div class="plan-captions-single-list">
          ${capsHtml}
        </div>
        <div class="card-footer-tip">
          🔒 <strong>Human-in-the-Loop</strong>: All drafts require human review before publishing. Say <em>"Make it shorter"</em> or <em>"Make it more exciting"</em> to revise!
        </div>
      </div>
    `;
  }

  // 2. Full Monthly Strategy Plan (Grouped by Weeks)
  const plan = data.plan;
  if (!plan) return '';

  const captionsByWeek = plan.captions_by_week || {};
  let weeksHtml = '';

  for (const [weekNum, captions] of Object.entries(captionsByWeek)) {
    const capsHtml = captions.map(cap => renderSingleCaptionSnippet(cap)).join('');
    weeksHtml += `
      <div class="plan-week-group">
        <div class="week-title">📅 Week ${escapeHtml(weekNum)}</div>
        <div class="week-captions-list">${capsHtml}</div>
      </div>
    `;
  }

  return `
    <div class="rich-card captions-plan-card">
      <div class="card-header-bar">
        <div class="plan-header-title">
          <span class="plan-badge">Draft Concepts</span>
          <strong>${escapeHtml(plan.month_name)} ${plan.year} Strategy Drafts</strong>
        </div>
        <span class="total-caps-count">${plan.total_captions} Posts Planned</span>
      </div>
      <div class="plan-weeks-container">
        ${weeksHtml}
      </div>
      <div class="card-footer-tip">
        🔒 <strong>Human-in-the-Loop</strong>: All posts remain drafts. Switch to the <strong>📋 Strategy Board</strong> above for one-click reviews and approvals!
      </div>
    </div>
  `;
}

function renderSingleCaptionSnippet(cap) {
  const platform = cap.platform || 'General';
  const hashtags = (cap.hashtags || []).map(h => (h.startsWith('#') ? h : `#${h}`)).join(' ');
  const versionsCount = cap.version_history ? cap.version_history.length : 0;
  const currentV = cap.version_number || cap.current_version || (versionsCount + 1);
  const rawText = cap.caption_text || cap.text || '';
  const charCount = rawText.length;
  const isAi = !!cap.is_ai_generated;

  return `
    <div class="caption-snippet-card" data-caption-id="${escapeHtml(cap.id)}">
      <div class="cap-card-top">
        <div class="cap-meta-left">
          <span class="platform-pill platform-${platform.toLowerCase()}">${escapeHtml(platform)}</span>
          <span class="cap-concept-title">${escapeHtml(cap.concept_title || 'Post Draft')}</span>
        </div>
        <div class="cap-meta-right">
          ${isAi 
            ? `<span class="ai-badge live-ai" title="Live generation via Gemini 2.5 Flash">⚡ Gemini AI</span>`
            : `<span class="ai-badge simulated-ai" title="Locally simulated prototype draft">🧪 Simulated Prototype</span>`}
          ${currentV > 1 ? `<span class="version-tag" title="Revision version">v${currentV}</span>` : ''}
          <span class="cap-char-count">${charCount} chars</span>
        </div>
      </div>

      <div class="cap-text-body" id="cap-text-${escapeHtml(cap.id)}">
        ${formatMarkdown(rawText)}
      </div>

      ${hashtags ? `<div class="cap-hashtags" id="cap-tags-${escapeHtml(cap.id)}">${escapeHtml(hashtags)}</div>` : ''}

      <div class="cap-actions-bar">
        <button class="btn btn-outline-xs btn-copy-caption" data-id="${escapeHtml(cap.id)}" title="Copy text & hashtags">
          📋 Copy
        </button>
        <button class="btn btn-outline-xs btn-edit-caption" data-id="${escapeHtml(cap.id)}" title="Revise copy">
          ✏️ Edit
        </button>
        ${versionsCount > 0 ? `
          <button class="btn btn-outline-xs btn-history-caption" data-id="${escapeHtml(cap.id)}" title="View previous versions">
            🕒 History (${versionsCount})
          </button>
        ` : ''}
      </div>

      <div class="version-history-drawer hidden" id="cap-hist-${escapeHtml(cap.id)}"></div>
    </div>
  `;
}

function renderNewsCard(data) {
  const article = data.article;
  if (!article) return '';

  return `
    <div class="rich-card news-item-card" data-article-id="${escapeHtml(article.id)}">
      <div class="card-header-bar">
        <span class="news-source-tag">${escapeHtml(article.source || 'Industry News')}</span>
        <span class="news-status">${escapeHtml(article.status)}</span>
      </div>
      <h4 class="news-headline">${escapeHtml(article.title)}</h4>
      <p class="news-summary">${escapeHtml(article.summary)}</p>
      <div class="news-actions">
        <button class="btn btn-primary-sm btn-approve-news" data-id="${escapeHtml(article.id)}">
          ✅ Approve Article
        </button>
        <button class="btn btn-secondary-sm btn-reject-news" data-id="${escapeHtml(article.id)}">
          🚫 Reject (Blacklist)
        </button>
      </div>
    </div>
  `;
}

function attachCardEvents(parent) {
  parent.querySelectorAll('.btn-copy-caption').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.id;
      const textEl = document.getElementById(`cap-text-${id}`);
      const tagEl = document.getElementById(`cap-tags-${id}`);
      const copyContent = `${textEl ? textEl.innerText : ''}\n\n${tagEl ? tagEl.innerText : ''}`.trim();
      navigator.clipboard.writeText(copyContent).then(() => {
        showToast('Caption copied to clipboard!', 'success');
      }).catch(() => {
        showToast('Failed to copy. Please copy manually.', 'warning');
      });
    });
  });

  parent.querySelectorAll('.btn-edit-caption').forEach(btn => {
    btn.addEventListener('click', () => {
      openCaptionEditor(btn.dataset.id);
    });
  });

  parent.querySelectorAll('.btn-history-caption').forEach(btn => {
    btn.addEventListener('click', () => {
      toggleVersionHistory(btn.dataset.id);
    });
  });

  parent.querySelectorAll('.btn-approve-news').forEach(btn => {
    btn.addEventListener('click', () => handleApproveNews(btn.dataset.id));
  });

  parent.querySelectorAll('.btn-reject-news').forEach(btn => {
    btn.addEventListener('click', () => handleRejectNews(btn.dataset.id));
  });
}

function toggleVersionHistory(captionId) {
  const drawer = document.getElementById(`cap-hist-${captionId}`);
  if (!drawer) return;

  if (!drawer.classList.contains('hidden')) {
    drawer.classList.add('hidden');
    return;
  }

  const cap = state.captions.find(c => c.id === captionId);
  if (!cap || !cap.version_history || cap.version_history.length === 0) {
    drawer.innerHTML = '<div class="empty-hist">No prior versions recorded.</div>';
    drawer.classList.remove('hidden');
    return;
  }

  drawer.innerHTML = `
    <div class="history-list-header">Previous Saved Versions:</div>
    ${cap.version_history.map(v => `
      <div class="version-entry">
        <div class="version-meta">
          <strong>Version ${v.version_number || v.version}</strong>
          <span>${formatTime(v.saved_at || v.created_at)}</span>
          ${(v.change_note || v.note) ? `<em>Note: ${escapeHtml(v.change_note || v.note)}</em>` : ''}
        </div>
        <div class="version-body">${escapeHtml(v.caption_text || v.text || '')}</div>
        <button class="btn btn-outline-xs btn-restore-v" data-id="${captionId}" data-v="${v.version_number || v.version}">
          ↺ Restore Version ${v.version_number || v.version}
        </button>
      </div>
    `).join('')}
  `;

  drawer.querySelectorAll('.btn-restore-v').forEach(rBtn => {
    rBtn.addEventListener('click', async () => {
      await restoreCaptionVersion(rBtn.dataset.id, parseInt(rBtn.dataset.v, 10));
    });
  });

  drawer.classList.remove('hidden');
}

async function restoreCaptionVersion(captionId, versionNum) {
  try {
    const updated = await api(`/captions/${captionId}/restore/${versionNum}`, { method: 'POST' });
    showToast(`Restored version ${versionNum}!`, 'success');

    const idx = state.captions.findIndex(c => c.id === captionId);
    if (idx !== -1) {
      state.captions[idx] = updated;
    }
    await loadCurrentConversation();
    renderStrategyBoard(state.captions);
  } catch (err) {
    showToast(`Restore failed: ${err.message}`, 'error');
  }
}

function openCaptionEditor(captionId) {
  let cap = state.captions.find(c => c.id === captionId);
  if (!cap) {
    const textEl = document.getElementById(`cap-text-${captionId}`) || document.getElementById(`board-text-${captionId}`);
    const tagEl = document.getElementById(`cap-tags-${captionId}`);
    cap = {
      id: captionId,
      text: textEl ? textEl.innerText : '',
      hashtags: tagEl ? tagEl.innerText.split(' ').filter(Boolean) : [],
    };
  }

  document.getElementById('edit-caption-id').value = cap.id;
  document.getElementById('edit-caption-text').value = cap.caption_text || cap.text || '';
  document.getElementById('edit-caption-hashtags').value = (cap.hashtags || []).join(' ');
  document.getElementById('edit-caption-note').value = '';

  openModal('caption-edit-modal');
}

// ============================================================================
// 8. Chat Input & Message Sending
// ============================================================================
async function handleSendMessage(messageText) {
  if (!messageText || !messageText.trim()) return;

  const stream = document.getElementById('chat-messages-stream');
  const cleanText = messageText.trim();

  const userMsg = {
    role: 'user',
    content: cleanText,
    created_at: new Date().toISOString(),
  };
  stream.appendChild(createMessageElement(userMsg));
  scrollToBottom();

  const inputEl = document.getElementById('chat-input-text');
  if (inputEl) {
    inputEl.value = '';
    inputEl.style.height = 'auto';
  }

  const indicator = document.createElement('div');
  indicator.className = 'chat-msg-row msg-model typing-row';
  indicator.id = 'typing-indicator-row';
  indicator.innerHTML = `
    <div class="preview-avatar soco-avatar">SoCo</div>
    <div class="msg-bubble-wrap">
      <div class="msg-bubble typing-bubble">
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
        <span class="typing-label">SoCo is strategizing...</span>
      </div>
    </div>
  `;
  stream.appendChild(indicator);
  scrollToBottom();

  try {
    const payload = {
      message: cleanText,
      year: state.currentConversation?.year,
      month: state.currentConversation?.month,
    };

    const resp = await api('/chat/message', {
      method: 'POST',
      body: JSON.stringify(payload),
    });

    document.getElementById('typing-indicator-row')?.remove();

    if (resp.message) {
      stream.appendChild(createMessageElement(resp.message));
      scrollToBottom();
    }
    await loadCaptions();
  } catch (err) {
    document.getElementById('typing-indicator-row')?.remove();
    showToast(`Could not send message: ${err.message}`, 'error');
  }
}

function scrollToBottom() {
  const stream = document.getElementById('chat-messages-stream');
  if (stream) {
    stream.scrollTop = stream.scrollHeight;
  }
}

// ============================================================================
// 9. Human-in-the-Loop News Approval & Platform Selection Modal
// ============================================================================
async function loadNews() {
  try {
    const news = await api('/news');
    state.news = news;
    const badge = document.getElementById('sidebar-news-count');
    if (badge) {
      badge.textContent = news.filter(n => n.status === 'pending_review').length;
    }
  } catch (err) {
    console.warn('Failed to load news:', err);
  }
}

async function handleApproveNews(articleId) {
  try {
    const res = await api(`/news/${articleId}/approve`, { method: 'POST' });
    showToast('Article approved! Select target platforms.', 'info');
    showPlatformSelectionModal(articleId, res.prompt);
  } catch (err) {
    showToast(`Approval failed: ${err.message}`, 'error');
  }
}

function showPlatformSelectionModal(articleId, promptText) {
  const article = state.news.find(n => n.id === articleId);

  const titleEl = document.getElementById('modal-article-title');
  if (titleEl) {
    titleEl.textContent = article ? article.title : 'Approved Industry Article';
  }

  const sourceEl = document.getElementById('modal-article-source');
  if (sourceEl) {
    sourceEl.textContent = article ? (article.source || 'Industry News') : 'Industry News';
  }

  const idEl = document.getElementById('modal-article-id');
  if (idEl) {
    idEl.value = articleId;
  }

  // Pre-check preferred platforms
  const userPreferred = state.profile?.preferred_platforms || ['LinkedIn', 'Instagram'];
  const prefLower = userPreferred.map(p => p.toLowerCase());

  document.querySelectorAll('#form-news-platforms input[name="news-platform"]').forEach(cb => {
    cb.checked = prefLower.includes(cb.value.toLowerCase());
  });

  openModal('news-platform-modal');
}

async function finalizeNewsPlatforms(articleId, platforms) {
  try {
    const res = await api(`/news/${articleId}/select-platforms`, {
      method: 'POST',
      body: JSON.stringify({ platforms }),
    });

    showToast(res.message || 'Draft captions generated for approved article!', 'success');
    await loadCaptions();
    await loadCurrentConversation();
    if (state.activeView === 'board') {
      renderStrategyBoard(state.captions);
    }
  } catch (err) {
    showToast(`Platform selection failed: ${err.message}`, 'error');
  }
}

async function handleRejectNews(articleId) {
  try {
    const res = await api(`/news/${articleId}/reject`, { method: 'POST' });
    showToast(res.message || 'Article rejected and blacklisted.', 'info');
    await loadNews();
  } catch (err) {
    showToast(`Rejection failed: ${err.message}`, 'error');
  }
}

// ============================================================================
// 10. Unified Monthly Strategy Board & Review Workflow
// ============================================================================
async function loadCaptions() {
  try {
    const caps = await api('/captions');
    state.captions = caps;

    const badge = document.getElementById('sidebar-caption-count');
    if (badge) badge.textContent = caps.length;

    const boardBadge = document.getElementById('sidebar-board-count');
    if (boardBadge) boardBadge.textContent = caps.length;

    renderStrategyBoard(state.captions);
  } catch (err) {
    console.warn('Failed to load captions:', err);
  }
}

function renderStrategyBoard(captions) {
  const container = document.getElementById('board-weeks-container');
  if (!container) return;

  const total = captions.length;
  const approved = captions.filter(c => c.status === 'approved').length;
  const draft = captions.filter(c => !c.status || c.status === 'draft').length;
  const revision = captions.filter(c => c.status === 'needs_revision').length;
  const rejected = captions.filter(c => c.status === 'rejected').length;

  const pct = total > 0 ? Math.round((approved / total) * 100) : 0;

  // Update Progress Bar & Counters
  const progressFill = document.getElementById('board-progress-fill');
  if (progressFill) progressFill.style.width = `${pct}%`;

  const progressLabel = document.getElementById('board-progress-label');
  if (progressLabel) {
    progressLabel.textContent = `Review Progress: ${approved} of ${total} Approved (${pct}%)`;
  }

  const statDraft = document.getElementById('stat-count-draft');
  if (statDraft) statDraft.textContent = draft;

  const statApproved = document.getElementById('stat-count-approved');
  if (statApproved) statApproved.textContent = approved;

  const statRevision = document.getElementById('stat-count-revision');
  if (statRevision) statRevision.textContent = revision;

  // Check if Week 5 exists
  const hasWeek5 = captions.some(c => c.week_number === 5);
  const tabWeek5 = document.getElementById('tab-week-5');
  if (tabWeek5) {
    tabWeek5.classList.toggle('hidden', !hasWeek5);
  }

  // Empty state handling
  if (total === 0) {
    container.innerHTML = `
      <div class="empty-stream-notice">
        <div class="spark-icon">📋</div>
        <h3>Your Monthly Strategy Board is Ready</h3>
        <p>Chat with SoCo to share your upcoming business activities and generate your 4-week structured content plan.</p>
        <button class="btn btn-primary" id="btn-empty-board-chat">💬 Open Monthly Chat</button>
      </div>
    `;
    container.querySelector('#btn-empty-board-chat')?.addEventListener('click', () => switchToView('chat'));
    return;
  }

  // Filter by active week tab
  let filteredCaptions = captions;
  if (state.activeBoardWeek !== 'all') {
    const targetWeek = parseInt(state.activeBoardWeek, 10);
    filteredCaptions = captions.filter(c => (c.week_number || 1) === targetWeek);
  }

  // Group by week numbers (1 to 5)
  const weeks = [1, 2, 3, 4, 5];
  let boardHtml = '';

  weeks.forEach(w => {
    const weekCaps = filteredCaptions.filter(c => (c.week_number || 1) === w);
    if (weekCaps.length === 0 && state.activeBoardWeek !== 'all') return;
    if (weekCaps.length === 0 && w === 5 && !hasWeek5) return;

    const cardsHtml = weekCaps.map(c => renderBoardPostCard(c)).join('');

    boardHtml += `
      <div class="board-week-column">
        <div class="board-week-header">
          <div class="week-heading">
            <span class="week-pill">Week ${w}</span>
            <span class="week-post-count">${weekCaps.length} ${weekCaps.length === 1 ? 'post' : 'posts'}</span>
          </div>
        </div>
        <div class="board-week-cards">
          ${cardsHtml || '<div class="empty-week-hint">No posts planned for this week.</div>'}
        </div>
      </div>
    `;
  });

  container.innerHTML = boardHtml;
  attachBoardCardEvents(container);
}

function renderBoardPostCard(cap) {
  const platform = cap.platform || 'General';
  const hashtags = (cap.hashtags || []).map(h => (h.startsWith('#') ? h : `#${h}`)).join(' ');
  const status = cap.status || 'draft';
  const rawText = cap.caption_text || cap.text || '';
  const currentV = cap.version_number || cap.current_version || (cap.version_history ? cap.version_history.length + 1 : 1);

  // Source Type Badge
  let sourceBadge = '<span class="badge-source badge-source-general">✨ Post</span>';
  const sType = String(cap.source_type || '').toUpperCase();
  if (sType.includes('EVENT') || sType.includes('USER')) {
    sourceBadge = '<span class="badge-source badge-source-event">📌 Planned Event</span>';
  } else if (sType.includes('OBSERVANCE') || sType.includes('HOLIDAY')) {
    sourceBadge = '<span class="badge-source badge-source-observance">🗓️ Observance</span>';
  } else if (sType.includes('NEWS')) {
    sourceBadge = '<span class="badge-source badge-source-news">📰 Timely News</span>';
  }

  // Status Pill
  let statusPill = `<span class="board-status-pill status-${status}">${status.replace('_', ' ')}</span>`;

  return `
    <div class="board-post-card" data-caption-id="${escapeHtml(cap.id)}" id="board-card-${escapeHtml(cap.id)}">
      <div class="board-card-header">
        <div class="board-card-badges">
          ${sourceBadge}
          <span class="platform-pill platform-${platform.toLowerCase()}">${escapeHtml(platform)}</span>
          ${statusPill}
        </div>
        <div class="board-card-controls">
          ${currentV > 1 ? `<span class="version-tag">v${currentV}</span>` : ''}
          <button class="btn-card-toggle" data-id="${escapeHtml(cap.id)}" title="Expand/Collapse">▾</button>
        </div>
      </div>

      <div class="board-card-concept">
        <strong>${escapeHtml(cap.concept_title || 'Post Draft')}</strong>
      </div>

      <div class="board-card-content" id="board-content-${escapeHtml(cap.id)}">
        <div class="board-text-body" id="board-text-${escapeHtml(cap.id)}">${formatMarkdown(rawText)}</div>
        ${hashtags ? `<div class="board-hashtags" id="board-tags-${escapeHtml(cap.id)}">${escapeHtml(hashtags)}</div>` : ''}
      </div>

      <div class="board-card-actions">
        <button class="btn-board-action btn-board-approve ${status === 'approved' ? 'action-active' : ''}" data-id="${escapeHtml(cap.id)}" title="Approve post draft">
          ✓ Approve
        </button>
        <button class="btn-board-action btn-board-revision ${status === 'needs_revision' ? 'action-active' : ''}" data-id="${escapeHtml(cap.id)}" title="Flag for conversational revision">
          ✏️ Needs Revision
        </button>
        <button class="btn-board-action btn-board-reject ${status === 'rejected' ? 'action-active' : ''}" data-id="${escapeHtml(cap.id)}" title="Reject draft">
          🚫 Reject
        </button>
        <button class="btn-board-action btn-board-edit" data-id="${escapeHtml(cap.id)}" title="Direct edit">
          Edit
        </button>
        <button class="btn-board-action btn-board-copy" data-id="${escapeHtml(cap.id)}" title="Copy text & hashtags">
          📋 Copy
        </button>
      </div>
    </div>
  `;
}

function attachBoardCardEvents(parent) {
  // Toggle collapse
  parent.querySelectorAll('.btn-card-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const card = document.getElementById(`board-card-${btn.dataset.id}`);
      if (card) {
        card.classList.toggle('collapsed');
        btn.textContent = card.classList.contains('collapsed') ? '▸' : '▾';
      }
    });
  });

  // Approve single
  parent.querySelectorAll('.btn-board-approve').forEach(btn => {
    btn.addEventListener('click', async () => {
      await updateSingleCaptionStatus(btn.dataset.id, 'approved');
    });
  });

  // Needs revision single
  parent.querySelectorAll('.btn-board-revision').forEach(btn => {
    btn.addEventListener('click', async () => {
      await updateSingleCaptionStatus(btn.dataset.id, 'needs_revision');
      showToast('Post flagged for revision. You can ask SoCo to adjust it in Chat!', 'info');
    });
  });

  // Reject single
  parent.querySelectorAll('.btn-board-reject').forEach(btn => {
    btn.addEventListener('click', async () => {
      await updateSingleCaptionStatus(btn.dataset.id, 'rejected');
    });
  });

  // Edit single
  parent.querySelectorAll('.btn-board-edit').forEach(btn => {
    btn.addEventListener('click', () => {
      openCaptionEditor(btn.dataset.id);
    });
  });

  // Copy single
  parent.querySelectorAll('.btn-board-copy').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.id;
      const textEl = document.getElementById(`board-text-${id}`);
      const tagEl = document.getElementById(`board-tags-${id}`);
      const copyContent = `${textEl ? textEl.innerText : ''}\n\n${tagEl ? tagEl.innerText : ''}`.trim();
      navigator.clipboard.writeText(copyContent).then(() => {
        showToast('Caption and hashtags copied to clipboard!', 'success');
      }).catch(() => {
        showToast('Failed to copy. Please copy manually.', 'warning');
      });
    });
  });
}

async function updateSingleCaptionStatus(captionId, newStatus) {
  try {
    const updated = await api(`/captions/${captionId}/status`, {
      method: 'POST',
      body: JSON.stringify({ status: newStatus }),
    });

    const idx = state.captions.findIndex(c => c.id === captionId);
    if (idx !== -1) {
      state.captions[idx] = updated;
    }

    renderStrategyBoard(state.captions);
    showToast(`Post status updated to "${newStatus.replace('_', ' ')}"!`, 'success');
  } catch (err) {
    showToast(`Status update failed: ${err.message}`, 'error');
  }
}

async function handleBulkApproveCaptions() {
  const pending = state.captions.filter(c => c.status !== 'approved');
  if (pending.length === 0) {
    showToast('All captions are already approved!', 'info');
    return;
  }

  try {
    const res = await api('/captions/bulk-status', {
      method: 'POST',
      body: JSON.stringify({
        status: 'approved',
        month: state.currentConversation?.month,
        year: state.currentConversation?.year,
      }),
    });

    showToast(`Bulk approved ${res.updated_count || pending.length} draft posts!`, 'success');
    await loadCaptions();
  } catch (err) {
    showToast(`Bulk approval failed: ${err.message}`, 'error');
  }
}

// ============================================================================
// 11. Notification Center Drawer
// ============================================================================
async function loadNotifications() {
  try {
    const data = await api('/notifications');
    state.notifications = data.notifications || [];
    state.unreadNotifsCount = data.unread_count || 0;

    const badge = document.getElementById('notif-badge');
    if (badge) {
      if (state.unreadNotifsCount > 0) {
        badge.textContent = state.unreadNotifsCount;
        badge.classList.remove('hidden');
      } else {
        badge.classList.add('hidden');
      }
    }

    renderNotificationDrawer(state.notifications);
  } catch (err) {
    console.warn('Failed to load notifications:', err);
  }
}

function renderNotificationDrawer(notifs) {
  const container = document.getElementById('notif-list');
  if (!container) return;

  if (!notifs || notifs.length === 0) {
    container.innerHTML = '<div class="empty-state">No notifications right now.</div>';
    return;
  }

  container.innerHTML = notifs.map(n => `
    <div class="notif-item ${n.read ? 'notif-read' : 'notif-unread'}" data-id="${escapeHtml(n.id)}">
      <div class="notif-top">
        <span class="notif-type">${escapeHtml(n.type)}</span>
        <span class="notif-time">${formatTime(n.created_at)}</span>
      </div>
      <div class="notif-title">${escapeHtml(n.title)}</div>
      <div class="notif-body">${escapeHtml(n.message)}</div>
      ${!n.read ? `
        <button class="btn-text-action btn-mark-notif-read" data-id="${escapeHtml(n.id)}">
          Mark as read
        </button>
      ` : ''}
    </div>
  `).join('');

  container.querySelectorAll('.btn-mark-notif-read').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      e.stopPropagation();
      await markNotificationRead(btn.dataset.id);
    });
  });
}

async function markNotificationRead(notifId) {
  try {
    await api(`/notifications/${notifId}/read`, { method: 'PUT' });
    await loadNotifications();
  } catch (err) {
    console.warn('Failed to mark read:', err);
  }
}

// ============================================================================
// 12. View Switcher (Chat vs Board vs Captions vs News)
// ============================================================================
function switchToView(viewName) {
  state.activeView = viewName;
  document.querySelectorAll('.sidebar-link').forEach(btn => btn.classList.remove('active'));

  const chatPanel = document.getElementById('chat-panel');
  const boardPanel = document.getElementById('strategy-board-panel');

  if (viewName === 'board') {
    document.getElementById('btn-view-board')?.classList.add('active');
    chatPanel?.classList.add('hidden');
    boardPanel?.classList.remove('hidden');
    renderStrategyBoard(state.captions);
  } else if (viewName === 'chat') {
    document.getElementById('btn-view-chat')?.classList.add('active');
    boardPanel?.classList.add('hidden');
    chatPanel?.classList.remove('hidden');
    loadCurrentConversation();
  } else if (viewName === 'captions') {
    document.getElementById('btn-view-captions')?.classList.add('active');
    boardPanel?.classList.add('hidden');
    chatPanel?.classList.remove('hidden');
    renderDedicatedCaptionsView();
  } else if (viewName === 'news') {
    document.getElementById('btn-view-news')?.classList.add('active');
    boardPanel?.classList.add('hidden');
    chatPanel?.classList.remove('hidden');
    renderDedicatedNewsView();
  }
}

function renderDedicatedCaptionsView() {
  const stream = document.getElementById('chat-messages-stream');
  if (!stream) return;

  if (state.captions.length === 0) {
    stream.innerHTML = `
      <div class="empty-stream-notice">
        <div class="spark-icon">📝</div>
        <h3>No Draft Captions Yet</h3>
        <p>Chat with SoCo to draft your monthly post ideas.</p>
        <button class="btn btn-primary" onclick="switchToView('chat')">Return to Chat</button>
      </div>
    `;
    return;
  }

  const capsHtml = state.captions.map(c => renderSingleCaptionSnippet(c)).join('');
  stream.innerHTML = `
    <div class="dedicated-view-container">
      <div class="dedicated-view-header">
        <h3>📝 All Saved Draft Captions (${state.captions.length})</h3>
        <p>Review and edit draft copy across your social platforms. None are auto-posted.</p>
      </div>
      <div class="captions-grid-dedicated">
        ${capsHtml}
      </div>
    </div>
  `;
  attachCardEvents(stream);
}

function renderDedicatedNewsView() {
  const stream = document.getElementById('chat-messages-stream');
  if (!stream) return;

  if (state.news.length === 0) {
    stream.innerHTML = `
      <div class="empty-stream-notice">
        <div class="spark-icon">📰</div>
        <h3>No News Articles Found</h3>
        <p>Click "Discover News" or ask SoCo in chat to find relevant industry announcements.</p>
        <button class="btn btn-primary" onclick="switchToView('chat')">Return to Chat</button>
      </div>
    `;
    return;
  }

  const newsHtml = state.news.map(n => renderNewsCard({ article: n })).join('');
  stream.innerHTML = `
    <div class="dedicated-view-container">
      <div class="dedicated-view-header">
        <h3>📰 Timely Industry News Review (${state.news.length})</h3>
        <p>Approve articles to draft relevant social posts, or reject to blacklist.</p>
      </div>
      <div class="news-list-dedicated">
        ${newsHtml}
      </div>
    </div>
  `;
  attachCardEvents(stream);
}

// ============================================================================
// 13. Event Binding & Wire-Up
// ============================================================================
function bindEvents() {
  document.getElementById('brand-logo')?.addEventListener('click', () => {
    if (state.token) {
      switchToView('chat');
    } else {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  });

  // Mobile Drawer Toggle & Actions
  const drawer = document.getElementById('mobile-nav-drawer');
  document.getElementById('btn-mobile-menu')?.addEventListener('click', () => {
    drawer?.classList.remove('hidden');
  });
  document.getElementById('btn-close-mobile-menu')?.addEventListener('click', () => {
    drawer?.classList.add('hidden');
  });

  ['mob-link-how', 'mob-link-ind', 'mob-link-why'].forEach(id => {
    document.getElementById(id)?.addEventListener('click', () => {
      drawer?.classList.add('hidden');
    });
  });

  document.getElementById('mob-btn-demo')?.addEventListener('click', () => {
    drawer?.classList.add('hidden');
    openModal('demo-modal');
  });
  document.getElementById('mob-btn-signup')?.addEventListener('click', async () => {
    drawer?.classList.add('hidden');
    await prefillSampleInvitation();
    setAuthModalTab('signup');
    openModal('auth-modal');
  });
  document.getElementById('mob-btn-login')?.addEventListener('click', () => {
    drawer?.classList.add('hidden');
    setAuthModalTab('login');
    openModal('auth-modal');
  });

  // 9-Industry Selector & Quick Chips
  const indSelect = document.getElementById('homepage-industry-select');
  if (indSelect) {
    indSelect.addEventListener('change', (e) => {
      updateIndustryShowcase(e.target.value);
    });
  }

  document.querySelectorAll('.ind-chip-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const ind = btn.dataset.industry;
      if (ind) {
        updateIndustryShowcase(ind);
      }
    });
  });

  // Dynamic Showcase Demo & Beta Buttons
  document.getElementById('btn-showcase-demo')?.addEventListener('click', (e) => {
    const ind = e.currentTarget.dataset.industry || state.selectedIndustry || 'construction_civil_engineering';
    launchDemoWorkspace(ind);
  });

  document.getElementById('btn-showcase-signup')?.addEventListener('click', async () => {
    const regIndSelect = document.getElementById('reg-industry');
    if (regIndSelect) {
      regIndSelect.value = state.selectedIndustry || 'construction_civil_engineering';
    }
    await prefillSampleInvitation();
    setAuthModalTab('signup');
    openModal('auth-modal');
  });

  // Global Demo buttons
  document.getElementById('btn-nav-demo')?.addEventListener('click', () => openModal('demo-modal'));
  document.getElementById('hero-try-demo-btn')?.addEventListener('click', () => openModal('demo-modal'));
  document.getElementById('btn-modal-quick-demo')?.addEventListener('click', () => openModal('demo-modal'));
  document.getElementById('btn-close-demo')?.addEventListener('click', () => closeModal('demo-modal'));

  // Demo modal pick buttons (all 9 industries)
  document.querySelectorAll('.demo-pick-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const ind = btn.dataset.industry;
      launchDemoWorkspace(ind);
    });
  });

  // Hero Actions (Request Beta Access)
  document.getElementById('hero-get-started-btn')?.addEventListener('click', () => {
    document.getElementById('beta-signup')?.scrollIntoView({ behavior: 'smooth' });
    document.getElementById('landing-beta-email')?.focus();
  });

  // Bottom Beta Signup Form
  const betaForm = document.getElementById('landing-beta-form');
  if (betaForm) {
    betaForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const emailInput = document.getElementById('landing-beta-email');
      const feedbackEl = document.getElementById('landing-beta-feedback');
      const email = emailInput?.value.trim();
      if (!email) return;

      if (feedbackEl) {
        feedbackEl.textContent = `🎉 Thank you! Beta access requested for ${email}. Complete your profile below.`;
        feedbackEl.classList.remove('hidden');
      }

      const regEmail = document.getElementById('reg-email');
      if (regEmail) regEmail.value = email;
      await prefillSampleInvitation();
      setAuthModalTab('signup');
      openModal('auth-modal');
    });
  }

  // Trio feature cards
  document.getElementById('trio-content-ideas')?.addEventListener('click', () => openModal('demo-modal'));
  document.getElementById('trio-ai-chat')?.addEventListener('click', () => openModal('demo-modal'));
  document.getElementById('trio-industry-news')?.addEventListener('click', () => openModal('demo-modal'));

  // Top Nav Buttons
  document.getElementById('btn-nav-signup')?.addEventListener('click', async () => {
    await prefillSampleInvitation();
    setAuthModalTab('signup');
    openModal('auth-modal');
  });

  document.getElementById('btn-nav-login')?.addEventListener('click', () => {
    setAuthModalTab('login');
    openModal('auth-modal');
  });

  document.getElementById('btn-nav-logout')?.addEventListener('click', () => {
    logoutUser(true);
  });

  document.getElementById('btn-close-auth')?.addEventListener('click', () => {
    closeModal('auth-modal');
  });

  // Auth Modal Tabs
  document.getElementById('tab-auth-signup')?.addEventListener('click', () => setAuthModalTab('signup'));
  document.getElementById('tab-auth-login')?.addEventListener('click', () => setAuthModalTab('login'));

  // Registration Form Submit
  document.getElementById('form-signup')?.addEventListener('submit', handleSignupSubmit);

  // Login Form Submit
  document.getElementById('form-login')?.addEventListener('submit', handleLoginSubmit);

  // Chat Form Submit
  document.getElementById('chat-form')?.addEventListener('submit', (e) => {
    e.preventDefault();
    const textEl = document.getElementById('chat-input-text');
    if (textEl) {
      handleSendMessage(textEl.value);
    }
  });

  // Chat Textarea Auto-expand & Enter-to-send
  const chatInput = document.getElementById('chat-input-text');
  if (chatInput) {
    chatInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSendMessage(chatInput.value);
      }
    });

    chatInput.addEventListener('input', () => {
      chatInput.style.height = 'auto';
      chatInput.style.height = `${Math.min(chatInput.scrollHeight, 160)}px`;
    });
  }

  // Suggestion Chips
  document.querySelectorAll('.chip-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const promptText = btn.dataset.prompt;
      if (promptText) {
        handleSendMessage(promptText);
      }
    });
  });

  // Header Quick Buttons
  document.getElementById('btn-switch-to-board')?.addEventListener('click', () => switchToView('board'));
  document.getElementById('btn-switch-to-chat')?.addEventListener('click', () => switchToView('chat'));

  document.getElementById('btn-find-news')?.addEventListener('click', () => {
    handleSendMessage('Please discover recent industry news and timely announcements for our location.');
  });

  document.getElementById('btn-show-holidays')?.addEventListener('click', () => {
    handleSendMessage('What upcoming observances or awareness themes should we highlight this month?');
  });

  // Strategy Board Controls
  document.getElementById('btn-bulk-approve')?.addEventListener('click', handleBulkApproveCaptions);

  // Strategy Board Week Tabs
  document.querySelectorAll('.board-tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.board-tab-btn').forEach(b => {
        b.classList.remove('active');
        b.setAttribute('aria-selected', 'false');
      });
      btn.classList.add('active');
      btn.setAttribute('aria-selected', 'true');
      state.activeBoardWeek = btn.dataset.week || 'all';
      renderStrategyBoard(state.captions);
    });
  });

  // News Platform Modal Controls
  document.getElementById('btn-close-news-modal')?.addEventListener('click', () => closeModal('news-platform-modal'));
  document.getElementById('btn-cancel-news-modal')?.addEventListener('click', () => closeModal('news-platform-modal'));

  document.getElementById('form-news-platforms')?.addEventListener('submit', (e) => {
    e.preventDefault();
    const articleId = document.getElementById('modal-article-id')?.value;
    const checked = Array.from(document.querySelectorAll('#form-news-platforms input[name="news-platform"]:checked'))
      .map(cb => cb.value);

    if (checked.length === 0) {
      showToast('Please select at least one social media platform.', 'warning');
      return;
    }

    closeModal('news-platform-modal');
    finalizeNewsPlatforms(articleId, checked);
  });

  // Notification Bell & Drawer
  document.getElementById('notif-bell')?.addEventListener('click', () => {
    const notifDrawer = document.getElementById('notif-drawer');
    notifDrawer?.classList.toggle('hidden');
  });

  document.getElementById('btn-close-notif')?.addEventListener('click', () => {
    document.getElementById('notif-drawer')?.classList.add('hidden');
  });

  // Sidebar Links Switcher
  document.getElementById('btn-view-chat')?.addEventListener('click', () => switchToView('chat'));
  document.getElementById('btn-view-board')?.addEventListener('click', () => switchToView('board'));
  document.getElementById('btn-view-captions')?.addEventListener('click', () => switchToView('captions'));
  document.getElementById('btn-view-news')?.addEventListener('click', () => switchToView('news'));

  // + New Month button
  document.getElementById('btn-new-month')?.addEventListener('click', async () => {
    await loadCurrentConversation();
    showToast('Loaded active monthly workspace.', 'info');
  });

  // Settings Modal
  document.getElementById('btn-nav-settings')?.addEventListener('click', openSettingsModal);
  document.getElementById('btn-sidebar-settings')?.addEventListener('click', openSettingsModal);
  document.getElementById('btn-close-settings')?.addEventListener('click', () => closeModal('settings-modal'));
  document.getElementById('form-settings')?.addEventListener('submit', handleSettingsSubmit);
  document.getElementById('btn-danger-delete')?.addEventListener('click', handleAccountDeletion);

  // Caption Edit Modal
  document.getElementById('btn-close-caption-edit')?.addEventListener('click', () => closeModal('caption-edit-modal'));
  document.getElementById('form-caption-edit')?.addEventListener('submit', handleCaptionEditSubmit);
}

function setAuthModalTab(tab) {
  const tabSignup = document.getElementById('tab-auth-signup');
  const tabLogin = document.getElementById('tab-auth-login');
  const formSignup = document.getElementById('form-signup');
  const formLogin = document.getElementById('form-login');

  if (tab === 'signup') {
    tabSignup?.classList.add('active');
    tabLogin?.classList.remove('active');
    formSignup?.classList.remove('hidden');
    formLogin?.classList.add('hidden');
  } else {
    tabLogin?.classList.add('active');
    tabSignup?.classList.remove('active');
    formLogin?.classList.remove('hidden');
    formSignup?.classList.add('hidden');
  }
}

async function prefillSampleInvitation() {
  const invInput = document.getElementById('reg-invitation');
  if (invInput && !invInput.value) {
    try {
      const data = await api('/auth/invitation/sample');
      if (data && data.code) {
        invInput.value = data.code;
      }
    } catch (err) {
      console.warn('Could not fetch sample invitation code:', err);
    }
  }
}

async function handleSignupSubmit(e) {
  e.preventDefault();
  const invitationCode = document.getElementById('reg-invitation').value.trim();
  const industry = document.getElementById('reg-industry').value;
  const businessName = document.getElementById('reg-biz-name').value.trim();
  const location = document.getElementById('reg-biz-location').value.trim();
  const description = document.getElementById('reg-biz-desc').value.trim();
  const email = document.getElementById('reg-email').value.trim();
  const password = document.getElementById('reg-password').value;

  const platforms = Array.from(document.querySelectorAll('#form-signup input[name="platform"]:checked'))
    .map(cb => cb.value);

  const submitBtn = document.getElementById('btn-submit-signup');
  submitBtn.disabled = true;
  submitBtn.textContent = 'Setting up your business...';

  try {
    const payload = {
      email,
      password,
      invitation_code: invitationCode,
      business_name: businessName,
      industry,
      business_description: description,
      business_location: location,
      preferred_platforms: platforms.length > 0 ? platforms : ['LinkedIn', 'Instagram'],
    };

    const res = await api('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    });

    state.token = res.token;
    localStorage.setItem('soco_token', res.token);
    state.user = res.user;
    state.profile = res.profile;

    closeModal('auth-modal');
    showToast(res.message || 'Welcome to SoCo!', 'success');
    await enterWorkspace();
  } catch (err) {
    showToast(`Registration failed: ${err.message}`, 'error');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Create Account & Enter Workspace';
  }
}

async function handleLoginSubmit(e) {
  e.preventDefault();
  const email = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;

  const submitBtn = document.getElementById('btn-submit-login');
  submitBtn.disabled = true;
  submitBtn.textContent = 'Signing in...';

  try {
    const res = await api('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    state.token = res.token;
    localStorage.setItem('soco_token', res.token);
    state.user = res.user;
    state.profile = res.profile;

    closeModal('auth-modal');
    showToast(`Welcome back, ${res.profile ? res.profile.business_name : 'Partner'}!`, 'success');
    await enterWorkspace();
  } catch (err) {
    showToast(`Sign in failed: ${err.message}`, 'error');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Sign In to SoCo';
  }
}

function openSettingsModal() {
  if (!state.profile) return;
  const p = state.profile;

  document.getElementById('set-biz-name').value = p.business_name || '';
  document.getElementById('set-biz-location').value = p.business_location || '';
  document.getElementById('set-biz-desc').value = p.business_description || '';
  document.getElementById('set-industry').value = p.industry || 'construction_civil_engineering';

  openModal('settings-modal');
}

async function handleSettingsSubmit(e) {
  e.preventDefault();
  const updates = {
    business_name: document.getElementById('set-biz-name').value.trim(),
    business_location: document.getElementById('set-biz-location').value.trim(),
    business_description: document.getElementById('set-biz-desc').value.trim(),
    industry: document.getElementById('set-industry').value,
  };

  try {
    const updated = await api('/business/profile', {
      method: 'PUT',
      body: JSON.stringify(updates),
    });

    state.profile = updated;
    closeModal('settings-modal');
    showToast('Settings saved successfully.', 'success');
    await enterWorkspace();
  } catch (err) {
    showToast(`Failed to update profile: ${err.message}`, 'error');
  }
}

async function handleAccountDeletion() {
  const confirmed = confirm(
    'Are you sure you want to permanently delete your business account?\n\n' +
    'This will wipe all monthly conversations, draft captions, and custom settings. ' +
    'This action cannot be undone.'
  );

  if (!confirmed) return;

  try {
    await api('/auth/account', { method: 'DELETE' });
    showToast('Account and business data permanently wiped.', 'info');
    closeModal('settings-modal');
    logoutUser(false);
  } catch (err) {
    showToast(`Deletion failed: ${err.message}`, 'error');
  }
}

async function handleCaptionEditSubmit(e) {
  e.preventDefault();
  const captionId = document.getElementById('edit-caption-id').value;
  const newText = document.getElementById('edit-caption-text').value.trim();
  const rawHashtags = document.getElementById('edit-caption-hashtags').value.trim();
  const note = document.getElementById('edit-caption-note').value.trim();

  const hashtags = rawHashtags ? rawHashtags.split(' ').map(h => h.trim()).filter(Boolean) : [];

  try {
    const updated = await api(`/captions/${captionId}/revise`, {
      method: 'POST',
      body: JSON.stringify({
        new_text: newText,
        new_hashtags: hashtags,
        note: note || 'User edited copy in workspace',
      }),
    });

    closeModal('caption-edit-modal');
    showToast('Revision saved with version history preserved.', 'success');

    const idx = state.captions.findIndex(c => c.id === captionId);
    if (idx !== -1) {
      state.captions[idx] = updated;
    }

    if (state.activeView === 'board') {
      renderStrategyBoard(state.captions);
    } else if (state.activeView === 'chat') {
      await loadCurrentConversation();
    } else {
      renderDedicatedCaptionsView();
    }
  } catch (err) {
    showToast(`Revision failed: ${err.message}`, 'error');
  }
}

function formatTime(isoStr) {
  if (!isoStr) return '';
  try {
    const d = new Date(isoStr);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  } catch {
    return '';
  }
}

// ============================================================================
// 14. App Bootstrap
// ============================================================================
document.addEventListener('DOMContentLoaded', () => {
  initApp();
});
