"""Comprehensive Phase 2 integration, security, and workflow tests for SoCo V4.2."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.auth import get_invitation_service, set_auth_service
from app.auth.auth_interface import AuthUser
from app.auth.firebase_auth import FirebaseAuthService
from app.auth.local_auth import LocalMockAuthService
from app.billing.spending_guard import get_spending_guard
from app.fast_api_app import app
from app.models.caption import CaptionSourceType
from app.models.industry import IndustryType
from app.models.news import ArticleApprovalStatus, NewsArticle
from app.models.profile import BusinessProfile, OnboardingInput
from app.news.news_service import (
    BaseNewsDiscoveryService,
    get_news_discovery_service,
    set_news_discovery_service,
)
from app.planning.ai_caption_engine import build_caption_prompt
from app.storage.firestore_store import (
    LocalDocumentRepository,
    set_persistence_repository,
)


class _VerifiedStubNewsService(BaseNewsDiscoveryService):
    """Deterministic verified (non-synthetic) news service for offline route tests."""

    def discover_news(self, profile: BusinessProfile, topic_filter: str | None = None, max_results: int = 4) -> list[NewsArticle]:
        topic = topic_filter or "regional infrastructure"
        return [
            NewsArticle(
                id="art_verified_001",
                title=f"State DOT Releases 2026 {topic.title()} Standards for {profile.business_location}",
                source="Engineering News-Record",
                url="https://www.enr.com/articles/2026-dot-standards",
                publication_date="2026-11-12",
                summary=f"Updated engineering guidelines impact municipal projects in {profile.business_location}.",
                relevance=f"Directly relevant to {profile.business_name}'s core projects.",
                industry=profile.industry.value,
                approval_status=ArticleApprovalStatus.PENDING,
                tags=["Infrastructure", "Compliance"],
                is_synthetic=False,
            )
        ]


@pytest.fixture
def env_setup():
    repo = LocalDocumentRepository()
    set_persistence_repository(repo)
    local_auth = LocalMockAuthService()
    fb_auth = FirebaseAuthService(fallback_service=local_auth)
    set_auth_service(fb_auth)
    guard = get_spending_guard()
    guard.reset_for_testing()
    inv_svc = get_invitation_service()
    inv_svc.create_invitation("PHASE2-BETA-KEY", max_uses=10)
    prev_news = get_news_discovery_service()
    client = TestClient(app)
    yield client, repo, fb_auth, guard
    set_news_discovery_service(prev_news)


def _register_user(client: TestClient, email: str, biz_name: str, industry: str = "construction_civil_engineering"):
    resp = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123!",
            "invitation_code": "PHASE2-BETA-KEY",
            "business_name": biz_name,
            "industry": industry,
            "business_description": f"{biz_name} delivering trusted local excellence and community services.",
            "business_location": "Atlanta, GA",
            "preferred_platforms": ["LinkedIn", "Instagram"],
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    return data["token"], data["user"], data["profile"]


# ============================================================================
# 1. Google Sign-In Verification, Beta Membership & Waitlist
# ============================================================================
def test_google_signin_routes_unapproved_approved_new_and_returning_users(env_setup):
    client, repo, fb_auth, _ = env_setup

    # Unapproved Google user -> 403 waitlist + persisted waitlist record
    unapproved_user = AuthUser(
        uid="google_uid_unapproved",
        email="waitlist.user@example.com",
        email_verified=True,
        business_id="biz_google_uid_unapproved",
    )
    with patch.object(fb_auth, "verify_google_id_token", return_value=unapproved_user):
        resp = client.post("/api/auth/google", json={"id_token": "fake-valid-firebase-id-token-001"})
        assert resp.status_code == 403
        detail = resp.json()["detail"]
        assert detail["code"] == "beta_waitlist_pending"
        assert detail["authorized"] is False
        assert repo.get_beta_waitlist_entry("waitlist.user@example.com") is not None

    # Admin approves user -> approved new user directed to /onboarding
    repo.approve_beta_member("waitlist.user@example.com", source="admin")
    with patch.object(fb_auth, "verify_google_id_token", return_value=unapproved_user):
        resp2 = client.post("/api/auth/google", json={"id_token": "fake-valid-firebase-id-token-002"})
        assert resp2.status_code == 200
        data2 = resp2.json()
        assert data2["authorized"] is True
        assert data2["onboarding_completed"] is False
        assert data2["next_route"] == "/onboarding"

    # Once user completes onboarding -> returning user directed to /chat
    prof = BusinessProfile.create_from_onboarding(
        OnboardingInput(
            business_name="Waitlist Approved Studio",
            industry=IndustryType.BEAUTY_SALON,
            business_description="Clean botanical salon and scalp studio in Austin.",
            business_location="Austin, TX",
            preferred_platforms=["Instagram"],
        ),
        business_id=unapproved_user.business_id,
        onboarding_completed=True,
    )
    repo.save_profile(prof)
    with patch.object(fb_auth, "verify_google_id_token", return_value=unapproved_user):
        resp3 = client.post("/api/auth/google", json={"id_token": "fake-valid-firebase-id-token-003"})
        assert resp3.status_code == 200
        data3 = resp3.json()
        assert data3["authorized"] is True
        assert data3["onboarding_completed"] is True
        assert data3["next_route"] == "/chat"


def test_beta_waitlist_registration_and_admin_controls(env_setup):
    client, repo, _, _ = env_setup

    # Public beta waitlist registration persists server-side
    wl = client.post("/api/beta/request", json={"email": "founder@localcafe.com", "business_name": "Maple Cafe"})
    assert wl.status_code == 200
    assert wl.json()["status"] == "pending"
    assert repo.get_beta_waitlist_entry("founder@localcafe.com") is not None

    # Invalid email rejected
    bad = client.post("/api/beta/request", json={"email": "not-an-email"})
    assert bad.status_code == 422

    # Demo account blocked from /api/admin/beta
    demo_resp = client.post("/api/auth/demo-login", json={"industry": "restaurant"})
    assert demo_resp.status_code == 200
    demo_headers = {"Authorization": f"Bearer {demo_resp.json()['token']}"}
    assert client.get("/api/admin/beta", headers=demo_headers).status_code == 403

    # Authenticated non-demo admin can approve & revoke beta membership
    admin_tok, _, _ = _register_user(client, "admin@civilfirm.com", "Admin Civil")
    admin_headers = {"Authorization": f"Bearer {admin_tok}"}
    approve_resp = client.post("/api/admin/beta/approve", json={"email": "founder@localcafe.com"}, headers=admin_headers)
    assert approve_resp.status_code == 200
    assert repo.is_beta_approved("founder@localcafe.com") is True

    revoke_resp = client.post("/api/admin/beta/revoke", json={"email": "founder@localcafe.com"}, headers=admin_headers)
    assert revoke_resp.status_code == 200
    assert repo.is_beta_approved("founder@localcafe.com") is False


# ============================================================================
# 2. 4-Step Onboarding Recovery & Settings Preference Influence
# ============================================================================
def test_onboarding_partial_recovery_and_settings_influence_ai_prompts(env_setup):
    client, repo, _, _ = env_setup
    token, user, _ = _register_user(client, "owner@acme.com", "Acme Co")
    headers = {"Authorization": f"Bearer {token}"}

    # Simulate partial step 1 save
    step1 = client.post(
        "/api/business/onboarding",
        headers=headers,
        json={
            "business_name": "Acme Civil Group",
            "industry": "Construction / Civil Engineering",
            "business_location": "Denver, CO",
            "website": "https://acmecivil.example",
            "business_description": "Bridge design and sustainable municipal engineering.",
            "brand_voices": ["Professional", "Educational"],
            "custom_instructions": "Avoid jargon and always close with a safety takeaway.",
            "target_audience": "City planners and infrastructure engineers",
            "preferred_platforms": ["LinkedIn", "Facebook"],
            "social_goals": ["Establish thought leadership", "Educate my audience"],
            "step": 2,
            "complete": False,
        },
    )
    assert step1.status_code == 200

    # Complete onboarding at step 4
    done = client.post(
        "/api/business/onboarding",
        headers=headers,
        json={
            "business_name": "Acme Civil Group",
            "industry": "Construction / Civil Engineering",
            "business_location": "Denver, CO",
            "website": "https://acmecivil.example",
            "business_description": "Bridge design and sustainable municipal engineering.",
            "brand_voices": ["Professional", "Educational"],
            "custom_instructions": "Avoid jargon and always close with a safety takeaway.",
            "target_audience": "City planners and infrastructure engineers",
            "preferred_platforms": ["LinkedIn", "Facebook"],
            "social_goals": ["Establish thought leadership", "Educate my audience"],
            "step": 4,
            "complete": True,
        },
    )
    assert done.status_code == 200
    assert done.json()["onboarding_completed"] is True

    # Verify preferences are injected into future AI prompts
    prof = repo.get_profile(user["business_id"])
    assert prof is not None
    sys_prompt, user_prompt = build_caption_prompt(
        profile=prof,
        concept_title="Bridge inspection milestone",
        source_type=CaptionSourceType.USER_EVENT,
        platform="LinkedIn",
    )
    assert "Avoid jargon and always close with a safety takeaway." in sys_prompt
    assert "City planners and infrastructure engineers" in sys_prompt
    assert "Establish thought leadership" in sys_prompt
    assert "https://acmecivil.example" in user_prompt


# ============================================================================
# 3. Chat Opening, Post-Draft Holiday Offer & Monthly Session Non-Duplication
# ============================================================================
def test_chat_opening_no_preloaded_holidays_and_post_draft_holiday_offer(env_setup):
    client, _, _, _ = env_setup
    token, _, _ = _register_user(client, "strat@biz.com", "Strat Builders")
    headers = {"Authorization": f"Bearer {token}"}

    # Creating a new monthly session begins ONLY with "What do you have going on for [Month]?"
    sess_resp = client.post("/api/conversations", headers=headers, json={"year": 2026, "month": 11})
    assert sess_resp.status_code == 200
    assert sess_resp.json()["created_new"] is True
    msgs = sess_resp.json()["conversation"]["messages"]
    assert len(msgs) == 1
    assert msgs[0]["content"] == "What do you have going on for November?"
    assert msgs[0]["card_type"] is None

    # Opening same month again prevents duplicates
    dup_resp = client.post("/api/conversations", headers=headers, json={"year": 2026, "month": 11})
    assert dup_resp.status_code == 200
    assert dup_resp.json()["created_new"] is False

    # Sending business updates generates drafts and ONLY THEN offers holidays
    chat_resp = client.post(
        "/api/chat/message",
        headers=headers,
        json={
            "message": "We completed a bridge foundation and are hosting an engineering safety seminar.",
            "year": 2026,
            "month": 11,
        },
    )
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    assert chat_data["total_captions"] > 0
    assert chat_data["holiday_offer"] is True

    # Verify no auto-generated holiday captions were added
    caps = client.get("/api/captions?month=November&year=2026&board_only=true", headers=headers).json()
    assert len(caps) > 0
    assert all(c["source_type"] == "user_event" for c in caps)

    # Natural-language decline dismisses the holiday offer cleanly
    decline = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": "No, continue without holidays", "year": 2026, "month": 11},
    )
    assert decline.status_code == 200
    assert decline.json()["action"] == "holiday_offer_declined"


# ============================================================================
# 4. Strategy Board, Editing Approved -> Draft, Saved Library & Tenant Isolation
# ============================================================================
def test_board_saved_library_revision_and_tenant_isolation(env_setup):
    client, _, _, _ = env_setup
    tok_a, _, _ = _register_user(client, "tenant_a@biz.com", "Tenant A Corp")
    tok_b, _, _ = _register_user(client, "tenant_b@biz.com", "Tenant B Corp")
    hdr_a = {"Authorization": f"Bearer {tok_a}"}
    hdr_b = {"Authorization": f"Bearer {tok_b}"}

    # Tenant A generates drafts
    client.post("/api/conversations", headers=hdr_a, json={"year": 2026, "month": 11})
    client.post(
        "/api/chat/message",
        headers=hdr_a,
        json={"message": "Launching our seasonal autumn menu and weekend tasting event.", "year": 2026, "month": 11},
    )
    caps = client.get("/api/captions?month=November&year=2026&board_only=true", headers=hdr_a).json()
    assert len(caps) > 0
    cap_id = caps[0]["id"]

    # Approve caption -> status becomes approved
    ap = client.post(f"/api/captions/{cap_id}/status", headers=hdr_a, json={"status": "approved"})
    assert ap.status_code == 200
    assert ap.json()["status"] == "approved"

    # Editing an approved caption MUST return it to draft and preserve revision history
    rev = client.post(f"/api/captions/{cap_id}/revise", headers=hdr_a, json={"new_text": "Updated caption copy for review."})
    assert rev.status_code == 200
    assert rev.json()["status"] == "draft"
    assert rev.json()["current_version"] == 2
    assert len(rev.json()["version_history"]) == 1

    # Save to library -> search, duplicate, delete
    saved = client.post(f"/api/captions/{cap_id}/save", headers=hdr_a)
    assert saved.status_code == 200
    assert saved.json()["saved_to_library"] is True

    lib = client.get("/api/captions?saved_only=true&search=Updated", headers=hdr_a).json()
    assert len(lib) == 1

    dup = client.post(f"/api/captions/{cap_id}/duplicate", headers=hdr_a)
    assert dup.status_code == 200
    dup_id = dup.json()["id"]
    assert dup.json()["concept_title"].endswith("(copy)")
    assert dup.json()["status"] == "draft"

    # Tenant B cannot access, edit, duplicate, or delete Tenant A's caption
    assert client.post(f"/api/captions/{cap_id}/save", headers=hdr_b).status_code == 404
    assert client.post(f"/api/captions/{cap_id}/duplicate", headers=hdr_b).status_code == 404
    assert client.delete(f"/api/captions/{dup_id}", headers=hdr_b).status_code == 404

    # Tenant A deletes duplicated saved caption
    assert client.delete(f"/api/captions/{dup_id}", headers=hdr_a).status_code == 200


# ============================================================================
# 5. Verified News Discovery & Explicit Add-to-Board Workflow
# ============================================================================
def test_verified_news_discovery_separate_approval_and_explicit_board_add(env_setup):
    client, _, _, _ = env_setup
    set_news_discovery_service(_VerifiedStubNewsService())

    tok, _, _ = _register_user(client, "news@biz.com", "News Civil Co")
    hdr = {"Authorization": f"Bearer {tok}"}

    disc = client.post("/api/news/discover", headers=hdr, json={"topic": "bridge funding", "max_results": 2})
    assert disc.status_code == 200
    articles = disc.json()["articles"]
    assert len(articles) == 1
    art = articles[0]
    assert art["is_synthetic"] is False
    assert art["url"].startswith("https://")
    assert art["approval_status"] == "pending"

    # Approve article (separate from caption approval)
    ap = client.post(f"/api/news/{art['id']}/status", headers=hdr, json={"status": "approved"})
    assert ap.status_code == 200

    # Generate caption with add_to_board=False
    gen = client.post(
        f"/api/news/{art['id']}/select-platforms",
        headers=hdr,
        json={"platforms": ["LinkedIn"], "add_to_board": False, "year": 2026, "month": 11},
    )
    assert gen.status_code == 200
    cap = gen.json()["created_captions"][0]
    assert cap["status"] == "draft"
    assert cap["in_strategy_board"] is False

    # Not on Strategy Board until explicitly added
    board_before = client.get("/api/captions?month=November&year=2026&board_only=true", headers=hdr).json()
    assert all(c["id"] != cap["id"] for c in board_before)

    added = client.post(f"/api/captions/{cap['id']}/add-to-board", headers=hdr, json={})
    assert added.status_code == 200
    assert added.json()["in_strategy_board"] is True


# ============================================================================
# 6. Social Media Holiday Selection (Selected-Only Generation & Explicit Board Add)
# ============================================================================
def test_observances_selection_and_explicit_generation(env_setup):
    client, _, _, _ = env_setup
    tok, _, _ = _register_user(client, "hol@biz.com", "Holiday Civil Co")
    hdr = {"Authorization": f"Bearer {tok}"}

    obs_resp = client.get("/api/observances?year=2026&month=11", headers=hdr)
    assert obs_resp.status_code == 200
    obs_data = obs_resp.json()
    assert obs_data["month_name"] == "November"
    assert len(obs_data["observances"]) >= 2
    assert "Industry specific" in obs_data["categories"]

    # Filter by National observance category
    nat_resp = client.get("/api/observances?year=2026&month=11&category=National%20observance", headers=hdr)
    assert nat_resp.status_code == 200
    assert all(o["category_label"] == "National observance" for o in nat_resp.json()["observances"])

    # Generate strictly for 1 selected observance and 1 platform
    chosen = obs_data["observances"][0]
    gen = client.post(
        "/api/observances/generate",
        headers=hdr,
        json={
            "year": 2026,
            "month": 11,
            "observances": [
                {
                    "name": chosen["name"],
                    "day": chosen["day"],
                    "date_str": chosen["date_str"],
                    "category": chosen["category"],
                    "description": chosen["description"],
                }
            ],
            "platforms": ["LinkedIn"],
        },
    )
    assert gen.status_code == 200
    assert gen.json()["count"] == 1
    cap = gen.json()["captions"][0]
    assert cap["in_strategy_board"] is False
    assert cap["status"] == "draft"


# ============================================================================
# 7. Demo Cannot Bypass Spending Safeguards & Production Token Isolation
# ============================================================================
def test_demo_cannot_bypass_spending_safeguards_and_prod_token_isolation(env_setup, monkeypatch):
    client, _, fb_auth, guard = env_setup

    demo_resp = client.post("/api/auth/demo-login", json={"industry": "construction_civil_engineering"})
    assert demo_resp.status_code == 200
    demo_token = demo_resp.json()["token"]
    demo_hdr = {"Authorization": f"Bearer {demo_token}"}

    # Simulate reaching the $20.00 hard monthly spending suspension cap
    guard.simulate_spending_increase(20.00)
    assert guard.get_system_summary().is_suspended is True

    # Demo chat request MUST be blocked by spending guard
    chat_blocked = client.post(
        "/api/chat/message",
        headers=demo_hdr,
        json={"message": "We completed a bridge retrofit.", "year": 2026, "month": 11},
    )
    assert chat_blocked.status_code == 200
    assert chat_blocked.json()["total_captions"] == 0
    assert chat_blocked.json()["message"]["card_type"] == "spending_limit"

    # Demo news discovery & observance generation MUST return 429 when suspended
    assert client.post("/api/news/discover", headers=demo_hdr, json={}).status_code == 429
    assert (
        client.post(
            "/api/observances/generate",
            headers=demo_hdr,
            json={
                "year": 2026,
                "month": 11,
                "observances": [{"name": "Veterans Day", "day": 11, "date_str": "2026-11-11"}],
                "platforms": ["LinkedIn"],
            },
        ).status_code
        == 429
    )

    # In production mode with Firebase active + ALLOW_DEMO_LOGIN=true:
    # isolated demo tokens work, while non-demo local tokens are strictly rejected (401).
    guard.reset_for_testing()
    monkeypatch.setenv("ALLOW_DEMO_LOGIN", "true")
    fb_auth._is_production = True
    fb_auth._firebase_available = True
    with patch("firebase_admin.auth.verify_id_token", side_effect=ValueError("Not a Firebase JWT")):
        # Isolated demo token still accepted on usage endpoint
        assert client.get("/api/business/usage", headers=demo_hdr).status_code == 200
        # Non-demo local token MUST be rejected in production
        local_user, local_tok = fb_auth._fallback.register_business(
            "non_demo@example.com", "StrongPassword123!", "PHASE2-BETA-KEY"
        ), None
        _, local_tok = fb_auth._fallback.login_business("non_demo@example.com", "StrongPassword123!")
        assert (
            client.get("/api/business/usage", headers={"Authorization": f"Bearer {local_tok}"}).status_code
            == 401
        )

