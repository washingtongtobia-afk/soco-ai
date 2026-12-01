# Integration boundaries
Preserve existing FastAPI/ADK/Gemini and Firebase project, API contracts, tenant isolation and $20 spending safeguard. Actual source/backend is not included here; inspect existing routes before mapping UI handlers. Keep the landing page layout and graphic assets. Use workspace CSS scoped to workspace pages. Replace local state and template generation with authenticated server calls; never trust client beta flags or user IDs. Google provider must be enabled in Firebase, authorized domains configured, and backend ID tokens verified. Enforce beta membership server-side using verified identity; use Firestore rules and server checks. Do not request Gmail inbox scopes. Beta request email delivery needs a configured provider. Keep demo isolated and rate-limited. No automatic publishing.

## Acceptance checklist
- Nine industry choices update only the left landing preview; no pricing link.
- New chat starts with one month-specific question; holidays offered after business drafts or explicit request. No holiday search; category dropdown retained.
- Board supports four weeks, edit, approve, copy, save. Saved library supports search/filter/duplicate/delete. Optional news/holiday drafts explicitly added to board.
- News must use verified source links and dates in production; example cards here are fictional. Holiday dates and relevance must be retrieved and verified for each month/industry/location. Demo only includes November 2026 sample holidays.
- Restore monthly sessions and business profile; prevent duplicate months; keep historical content unchanged on preference updates.
- Onboarding and settings share profile fields; persist changes on server; confirm permanent conversational preference updates. Demo tone generation is template-based, not AI.
- Sign-in: new approved user onboarding; returning approved user restores session; unapproved user waitlist. Demo no credentials. Configure real Google OAuth and invitations separately.
- Test desktop/mobile, accessibility, all navigation, actual API failures, authentication, account isolation, refresh, and spending cap before deploying. This package has JS syntax checks only, not browser or backend integration tests.


## V4.2 page map
Use screens.json as the page manifest. Preserve approved layout, copy, purple/white palette, colorful accents and limited emoji. Landing industry preview remains embedded and has an independent review page. Connect real Firebase Google auth, beta authorization, profile persistence, monthly session data, verified news/holidays and AI caption endpoints to existing backend; do not replace production backend with localStorage. Use authenticated UID and business/month scopes. No auto-publishing. No holiday search. Keep new chat free of preloaded holidays. Validate mobile widths 320, 375, 390, 768 and desktop; check all navigation, auth and persistence before deployment. Do not deploy automatically.
