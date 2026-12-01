# Changelog

All notable changes to the SoCo AI Social Media Strategist are documented in this file.

## [4.2.0] - 2026-11-30

### Added
- **Approved SoCo V4.2 Multi-Page Frontend**: Integrated all 12 approved HTML screens plus the master design directory (`/`, `/industry-preview`, `/chat`, `/strategy-board`, `/saved-captions`, `/industry-news`, `/month-observances`, `/conversation-history`, `/onboarding`, `/settings`, `/signin`, `/beta`, `/design-directory`) and shared CSS/JS/PNG assets into FastAPI via `app/frontend_v42.py`.
- **Firebase Google Sign-In & Server-Side Beta Authorization**: Added Firebase Google ID token verification (`POST /api/auth/google`), public Firebase Web Auth config (`GET /api/auth/config`), authenticated session inspection (`GET /api/auth/session`), persistent Firestore beta waitlist registration (`POST /api/beta/request`), server-enforced beta allowlist/membership (`GET/POST /api/admin/beta*`), and beta invitation code redemption during sign-in or registration (default `openid/email/profile` scopes only; no Gmail inbox scopes).
- **4-Step Business Onboarding & Expanded Profile Persistence**: Extended `BusinessProfile` and Firestore persistence with `website`, `brand_voices`, `custom_instructions`, `target_audience`, `social_goals`, `onboarding_completed`, and `onboarding_step` for incomplete onboarding recovery (`POST /api/business/onboarding`) and prompt injection into future AI generation while preserving historical captions unchanged.
- **V4.2 Monthly Strategist Chat & Post-Draft Holiday Offer**: New monthly sessions (`POST /api/conversations`, `GET /api/conversations/current`) open strictly with `"What do you have going on for [Month]?"` without preloading holidays or news; relevant social media holidays are offered only after initial four-week business drafts are generated (interactive buttons via `POST /api/conversations/{year}/{month}/holiday-offer` and natural-language replies).
- **Saved Draft Captions Library & Strategy Board Sync**: Added `POST /api/captions/{id}/save`, `POST /api/captions/{id}/add-to-board`, `POST /api/captions/{id}/duplicate`, and `DELETE /api/captions/{id}`, plus search/platform/month/status filtering, full revision history restoration, and automatic return to `draft` status whenever an approved caption is edited.
- **Live Verified Industry News Review**: Added `POST /api/news/discover` (Gemini Search grounding with verified publishers, publication dates, and clickable original URLs; zero fictional articles in live workflow) and `POST /api/news/{id}/status` keeping article approval separate from caption approval and board insertion explicit.
- **Social Media Holiday Selection**: Added `GET /api/observances` (category dropdown filter, no search bar, tailored by industry/location/month/year) and `POST /api/observances/generate` generating drafts strictly for selected observances and platforms.
- **Full Firestore Persistence & Staging Isolation**: Completed read-through/write-through Firestore persistence across profiles, conversations, captions, news, and beta waitlist/membership with `FIRESTORE_COLLECTION_PREFIX` isolation.
- **Comprehensive Test Coverage**: Added `tests/unit/test_v42_frontend_routes.py` and `tests/unit/test_v42_phase2_integration.py` (147 total passing unit & integration tests).

### Changed
- Hardened isolated interactive demo sessions (`ALLOW_DEMO_LOGIN=true`) via `FirebaseAuthService.issue_demo_session` so demo accounts never pollute Firebase Authentication, cannot bypass `$20` `SpendingGuard` or per-business/per-minute limits, remain blocked (`403`) from admin endpoints, and non-demo local tokens are strictly rejected (`401`) in production.
- Fixed a CSS flex-basis bug in `frontend/soco-v4.2/workspace.css` (`.filters button`) and added minor mobile touch-target sizing while strictly preserving all 12 approved screen designs.

### Preserved
- Google ADK workflow, `gemini-3.8-flash` primary model, A2A and Reasoning Engine routes, existing email/password accounts, existing invitation functionality, PDF export, business-level tenant isolation, and the `$20.00` automatic spending suspension safeguard (`25/day`, `250/month`, `5 req/min`).

## [1.0.0] - 2026-10-25
- Initial public release of SoCo AI Social Media Strategist on Cloud Run with ADK workflow, 9-industry support, Strategy Board, live news discovery, and `$20` spending safeguards.
