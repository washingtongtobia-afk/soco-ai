# SoCo — AI-Powered Social Media Strategist & Content Agent (v4.2.0)

[![Release](https://img.shields.io/badge/Release-v4.2.0-7624ff.svg)]()
[![Tests](https://img.shields.io/badge/Tests-147%20Passing-brightgreen.svg)]()
[![Model](https://img.shields.io/badge/Model-Gemini%203.8%20Flash%20(Vertex%20AI)-blue.svg)]()
[![Cloud](https://img.shields.io/badge/Deployed-Google%20Cloud%20Run-blue.svg)]()
[![Cost](https://img.shields.io/badge/Idle%20Compute-%240.00%2Fmo%20(Serverless)-success.svg)]()

> **Production App:** [https://soco-web-skcy3yz26q-ue.a.run.app](https://soco-web-skcy3yz26q-ue.a.run.app)

**SoCo** is a conversational AI social media strategist built on **Google's Agent Development Kit (ADK)** and powered by **Gemini 3.8 Flash on Vertex AI**. Designed for 9 SMB industry verticals, SoCo turns one monthly conversation into a tailored four-week content strategy with revision history, human-in-the-loop verified industry news curation, optional social media holiday selection, and strict cost and security safeguards. Nothing publishes automatically.

---

## Key Features (v4.2.0)

- **12 Dedicated Responsive Pages**: Purpose-built multi-page SaaS experience (`/`, `/industry-preview`, `/chat`, `/strategy-board`, `/saved-captions`, `/industry-news`, `/month-observances`, `/conversation-history`, `/onboarding`, `/settings`, `/signin`, `/beta`) verified across desktop, tablet, and mobile widths (`320px`–`1440px`).
- **Firebase Google Sign-In & Private Beta Authorization**: Server-verified Firebase ID tokens (`openid`, `email`, `profile` scopes only — no Gmail inbox access), persistent Firestore beta waitlist & membership allowlist, beta invitation code redemption, existing account sign-in, and an isolated Interactive Demo mode.
- **4-Step Business Onboarding & Persistent Settings**: Captures and persists business name, industry, location, website, description, brand voices, custom writing instructions, target audience, preferred platforms, and social goals in Firestore with incomplete onboarding recovery and prompt injection into all future AI drafts (historical drafts remain unchanged).
- **Focused Monthly Strategist Chat**: Every new monthly session begins with only `"What do you have going on for [Month]?"` (no preloaded holidays or news). Generates personalized four-week business drafts first, then offers relevant social media holidays via interactive buttons or natural language.
- **Strategy Board & Saved Draft Captions**: Four-week content board with inline editing, version history (`v1`, `v2`, ...) and version restore, approval/undo (editing an approved caption automatically returns it to draft), clipboard copy, content library search/filtering, duplication, and deletion.
- **Live Verified Industry News Review**: Powered by Gemini Search grounding to surface real articles with verified publishers, publication dates, and clickable original URLs. Article approval stays separate from caption approval, and generated news drafts are explicitly added to the Strategy Board.
- **Social Media Holiday Selection**: Deterministic multi-year calendar and industry observance recommendations filtered by category dropdown (no search bar), generating captions strictly for user-selected observances and platforms.
- **Hard Cost & Rate Safeguards**: Enforced across both authenticated accounts and isolated demo sessions — 5 req/min sliding window, 25 daily / 250 monthly requests per business, and an automated **$20.00 hard monthly spending suspension cap** (within a $25 budget).

---

## Supported Industry Verticals (9)

| Industry | Focus Areas & Tone | Primary Platforms |
| :--- | :--- | :--- |
| **Construction / Civil Engineering** | Heavy civil projects, municipal infrastructure, OSHA safety, structural engineering | LinkedIn, Facebook, Instagram |
| **Nonprofit** | Donor stewardship, volunteer mobilization, fundraising, community impact | Instagram, LinkedIn, Facebook |
| **Restaurant / Café** | Seasonal menus, chef specials, kitchen craft, inviting local hospitality | Instagram, Facebook |
| **Law Office** | Statutory compliance, client education, rights overview (with mandatory legal disclaimer) | LinkedIn, Facebook |
| **Real Estate** | Open houses, neighborhood highlights, listings, market guidance | Instagram, Facebook, LinkedIn |
| **E-commerce / Retail** | Product launches, seasonal collections, customer stories | Instagram, Facebook |
| **Beauty / Salon** | Services, transformations, seasonal looks, client care | Instagram, Facebook |
| **Fitness / Healthcare** | Wellness workshops, movement, preventive community health | Facebook, Instagram |
| **Education** | Family nights, student milestones, educator spotlights, programs | Facebook, LinkedIn, Instagram |

---

## Architecture & Technology Stack

```mermaid
graph TD
    Client["SoCo V4.2 Multi-Page Web App (12 HTML Routes + Scoped CSS/JS)"] -->|"HTTPS / REST + Firebase ID Token"| CloudRun["Google Cloud Run (soco-web)<br/>Scale-to-Zero (min=0)"]
    CloudRun --> Auth["Firebase Authentication & Beta Guard<br/>(Google Sign-In + Allowlist + Invitations)"]
    CloudRun --> Gateway["FastAPI Gateway & V4.2 Endpoints"]
    Gateway --> SpendingGuard["SpendingGuard & Rate Limiter<br/>($20 Auto-Suspension Cap)"]
    Gateway --> ADK["Unified Google ADK Workflow<br/>(soco_entrypoint_node + A2A)"]
    ADK --> VertexAI["Vertex AI Gemini 3.8 Flash + Search Grounding<br/>(google-genai SDK)"]
    Gateway --> Firestore["Cloud Firestore Native<br/>(Profiles, Sessions, Captions, News, Beta Waitlist)"]
```

### Technology Stack
- **AI Framework & Models**: Google Agent Development Kit (ADK), `google-genai` SDK, `gemini-3.8-flash` (primary via Vertex AI `global`), `gemini-2.5-flash` (live Google Search grounding)
- **Backend**: Python 3.11+/3.12, FastAPI, Uvicorn, Pydantic v2, A2A protocol support
- **Authentication**: Firebase Authentication (Google Sign-In ID token verification + Email/Password + server-enforced beta allowlist & invitation codes)
- **Persistence**: Google Cloud Firestore Native (`us-east1`) with strict `business_id` multi-tenant partitioning and optional `FIRESTORE_COLLECTION_PREFIX` for staging isolation
- **Frontend**: Approved SoCo V4.2 multi-page HTML5, scoped CSS3 (`styles.css`, `workspace.css`), vanilla ES6+ JavaScript (`app.js`, `workspace.js`)
- **Hosting**: Google Cloud Run (`us-east1`, serverless scale-to-zero)

---

## Security & Multi-Tenancy

- **Server-Side Identity & Beta Verification**: Firebase ID tokens are verified cryptographically on every request via `firebase_admin.auth.verify_id_token`. Client flags or user IDs are never trusted; unapproved Google identities receive `403 Forbidden` and are placed on the persistent waitlist.
- **Zero-Trust Multi-Tenancy**: All Firestore reads and mutations are strictly scoped to the verified `business_id`.
- **Isolated Interactive Demo**: Demo sessions (`ALLOW_DEMO_LOGIN=true`) run in dedicated `demo_<industry>@soco.local` namespaces, are blocked (`403`) from `/api/admin/*`, never pollute Firebase Auth, and remain fully subject to `SpendingGuard`.
- **No Auto-Publishing & Minimal OAuth Scopes**: SoCo never connects to social posting APIs and never requests Gmail inbox scopes.

---

## Testing

```bash
# Run full unit and integration suite (147 tests)
uv run pytest tests/unit tests/integration

# Run V4.2 frontend route and Phase 2 integration tests
uv run pytest tests/unit/test_v42_frontend_routes.py tests/unit/test_v42_phase2_integration.py
```

---

## Local Development Setup

1. **Install dependencies:**
   ```bash
   git clone https://github.com/washingtongtobia-afk/soco-ai.git
   cd soco-ai
   uv sync
   ```
2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Fill in GOOGLE_CLOUD_PROJECT, Firebase Web config, and SOCO_AUTH_SECRET
   ```
3. **Authenticate Google Cloud (Vertex AI & Firestore):**
   ```bash
   gcloud auth application-default login
   ```
4. **Start the local server:**
   ```bash
   uv run uvicorn app.fast_api_app:app --host 127.0.0.1 --port 8000 --reload
   ```
   Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** (or `/design-directory` to browse all 12 screens).

---

## License
This project is licensed under the Apache License, Version 2.0.
