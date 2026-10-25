"""
Phase 2 Complete Test Suite
Validates the full scope of Phase 2 improvements:
1. All 9 supported industries & demo provisioning
2. Multi-year dynamic floating holidays & curated holiday limits (2025-2030+)
3. Conversational monthly content strategy creation without trigger phrases
4. Targeted weekly/post conversational caption revisions
5. Bulk caption status review endpoint (POST /api/captions/bulk-status)
6. Human-in-the-loop news approval, platform selection & blacklisting
"""

import pytest
from fastapi.testclient import TestClient

from app.auth import get_invitation_service
from app.config.industries import get_industry_profile, list_supported_industries
from app.fast_api_app import app
from app.models.caption import CaptionDraft, CaptionSourceType, CaptionStatus
from app.models.industry import IndustryType
from app.news.news_service import MockNewsDiscoveryService
from app.planning.calendar_service import get_curated_month_observances, get_month_observances
from app.storage.firestore_store import LocalDocumentRepository, set_persistence_repository
from app.workflow_nodes import extract_business_activities


@pytest.fixture
def test_repo():
    repo = LocalDocumentRepository()
    set_persistence_repository(repo)
    return repo


@pytest.fixture
def client(test_repo):
    inv_svc = get_invitation_service()
    inv_svc.create_invitation("PHASE2-TEST-KEY", max_uses=20)
    return TestClient(app)


# ============================================================================
# 1. 9 Industries & Demo Provisioning
# ============================================================================
def test_all_nine_industries_configured():
    """Verify list_supported_industries() returns all 9 approved industries."""
    supported = list_supported_industries()
    assert len(supported) == 9

    expected_ids = {
        "construction_civil_engineering",
        "nonprofit",
        "restaurant",
        "law_office",
        "real_estate",
        "ecommerce_retail",
        "beauty_salon",
        "fitness_healthcare",
        "education",
    }
    actual_ids = {ind.id for ind in supported}
    assert actual_ids == expected_ids


def test_industry_profiles_completeness():
    """Verify each of the 9 industries has complete tone, voice, hashtags, and 12-month observances."""
    for ind_type in IndustryType:
        profile = get_industry_profile(ind_type)
        assert profile is not None
        assert profile.display_name
        assert profile.tone
        assert profile.voice
        assert len(profile.recommended_hashtags) >= 3
        # Ensure observances are configured
        assert len(profile.observances) >= 4


def test_demo_login_for_all_nine_industries(client):
    """Verify instant demo login works cleanly for all 9 industries."""
    for ind_type in IndustryType:
        resp = client.post("/api/auth/demo-login", json={"industry": ind_type.value})
        assert resp.status_code == 200, f"Demo login failed for {ind_type.value}: {resp.text}"
        data = resp.json()
        assert "token" in data
        assert data["profile"]["industry"] == ind_type.value
        assert data["user"]["business_id"].startswith("biz_")


# ============================================================================
# 2. Multi-Year Holiday Engine (2025-2030+)
# ============================================================================
def test_multi_year_dynamic_floating_holidays():
    """Verify floating holiday calculations across multi-year cycles (2025 to 2030)."""
    # 1. Thanksgiving: 4th Thursday in November
    tg_dates = {
        2025: 27,
        2026: 26,
        2027: 25,
        2028: 23,
        2029: 22,
        2030: 28,
    }
    for year, expected_day in tg_dates.items():
        obs = get_month_observances(year, 11, IndustryType.RESTAURANT)
        names_to_days = {o.name: o.day for o in obs}
        assert "Thanksgiving Day" in names_to_days, f"Thanksgiving Day missing in {year}"
        assert names_to_days["Thanksgiving Day"] == expected_day, (
            f"Thanksgiving {year} expected {expected_day}, got {names_to_days['Thanksgiving Day']}"
        )

    # 2. Memorial Day: Last Monday in May
    mem_dates = {
        2025: 26,
        2026: 25,
        2027: 31,
        2028: 29,
        2029: 28,
        2030: 27,
    }
    for year, expected_day in mem_dates.items():
        obs = get_month_observances(year, 5, IndustryType.CONSTRUCTION_CIVIL_ENGINEERING)
        names_to_days = {o.name: o.day for o in obs}
        assert "Memorial Day" in names_to_days, f"Memorial Day missing in {year}"
        assert names_to_days["Memorial Day"] == expected_day, (
            f"Memorial Day {year} expected {expected_day}, got {names_to_days['Memorial Day']}"
        )


def test_curated_holiday_limit():
    """Verify get_curated_month_observances returns top 2-3 curated holidays by default."""
    for month in range(1, 13):
        curated = get_curated_month_observances(2026, month, IndustryType.RESTAURANT, limit=3)
        assert len(curated) <= 3
        # Should be sorted by day or category
        assert all(isinstance(o.day, int) for o in curated)


# ============================================================================
# 3. Conversational Monthly Routing & Activity Extraction
# ============================================================================
def test_business_activity_extraction():
    """Verify natural business activities are correctly recognized as planning triggers."""
    message = (
        "Hey SoCo! In November we have our annual customer appreciation gala on the 12th, "
        "launching our holiday espresso blend on the 18th, and offering a 20% Black Friday weekend special."
    )
    activities = extract_business_activities(message)
    assert len(activities) >= 2
    combined = " ".join(activities).lower()
    assert "appreciation" in combined or "gala" in combined
    assert "espresso" in combined or "blend" in combined or "holiday" in combined


def test_conversational_monthly_plan_generation(client, test_repo):
    """Verify natural business events trigger a 4-week monthly plan without explicit trigger words."""
    # Register business via client
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "test_conv_plan@example.com",
            "password": "Password123!",
            "invitation_code": "PHASE2-TEST-KEY",
            "business_name": "Copper & Oak Bistro",
            "industry": "restaurant",
            "business_location": "Portland, OR",
            "business_description": "Farm-to-table bistro and natural wine bar",
        },
    )
    assert reg_resp.status_code == 200
    token = reg_resp.json()["token"]
    user_id = reg_resp.json()["user"]["business_id"]
    headers = {"Authorization": f"Bearer {token}"}

    message = (
        "Hey SoCo! For this month we are unveiling our autumn tasting menu on the 5th, "
        "hosting a local craft brewer tap takeover on the 15th, and rolling out weekend brunch specials."
    )

    chat_resp = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": message, "year": 2026, "month": 11},
    )
    assert chat_resp.status_code == 200
    data = chat_resp.json()
    msg = data["message"]
    assert msg["card_type"] == "captions"
    assert "plan" in msg["card_data"]
    plan = msg["card_data"]["plan"]
    assert plan["total_captions"] >= 4

    # Verify captions exist in repository
    saved_caps = test_repo.list_captions(user_id)
    assert len(saved_caps) >= 4


def test_single_caption_routing_isolated(client):
    """Verify asking for a single post does NOT trigger generate_monthly_plan."""
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "test_single_caption@example.com",
            "password": "Password123!",
            "invitation_code": "PHASE2-TEST-KEY",
            "business_name": "Metro Law Group",
            "industry": "law_office",
            "business_location": "Atlanta, GA",
            "business_description": "Corporate compliance and litigation",
        },
    )
    token = reg_resp.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    single_request = "Can you draft a quick LinkedIn post reminding business owners to review their quarterly commercial leases?"
    chat_resp = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": single_request, "year": 2026, "month": 11},
    )
    assert chat_resp.status_code == 200
    data = chat_resp.json()
    msg = data["message"]
    assert msg["card_type"] == "captions"
    assert "captions" in msg["card_data"]
    assert len(msg["card_data"]["captions"]) == 1
    assert "plan" not in msg["card_data"]


# ============================================================================
# 4. Targeted Conversational Caption Revision
# ============================================================================
def test_targeted_week_revision(client, test_repo):
    """Verify 'revise week 2 post' updates specifically the week 2 caption and creates version history."""
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "test_week_rev@example.com",
            "password": "Password123!",
            "invitation_code": "PHASE2-TEST-KEY",
            "business_name": "Peak Fitness Club",
            "industry": "fitness_healthcare",
            "business_location": "Denver, CO",
            "business_description": "Functional fitness and performance mobility",
        },
    )
    token = reg_resp.json()["token"]
    user_id = reg_resp.json()["user"]["business_id"]
    headers = {"Authorization": f"Bearer {token}"}

    # First seed 4 weeks of captions
    for w in range(1, 5):
        cap = CaptionDraft(
            id=f"peak_cap_{w}",
            business_id=user_id,
            month="November",
            year=2026,
            week_number=w,
            suggested_date=f"2026-11-{w*7:02d}",
            platform="Instagram",
            caption_text=f"Original draft for week {w} fitness training.",
            hashtags=["#Fitness", "#Training"],
            concept_title=f"Week {w} • Strength Tip",
            source_type=CaptionSourceType.USER_EVENT,
            status=CaptionStatus.DRAFT,
            tone="Motivational",
            voice="Coach",
        )
        test_repo.save_caption(user_id, cap)

    # Request revision targeting week 2
    revision_prompt = "Can you revise the week 2 post to be shorter, punchier, and focus on morning mobility?"
    chat_resp = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": revision_prompt, "year": 2026, "month": 11},
    )
    assert chat_resp.status_code == 200
    data = chat_resp.json()
    msg = data["message"]
    assert msg["card_type"] == "captions"
    assert "captions" in msg["card_data"]
    revised = msg["card_data"]["captions"][0]
    assert revised["week_number"] == 2
    assert revised["version_number"] >= 2
    assert len(revised["version_history"]) >= 1


# ============================================================================
# 5. Bulk Caption Status API
# ============================================================================
def test_bulk_caption_status_approval_endpoint(client, test_repo):
    """Verify POST /api/captions/bulk-status approves all or filtered captions."""
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "test_bulk_status@example.com",
            "password": "Password123!",
            "invitation_code": "PHASE2-TEST-KEY",
            "business_name": "Prestige Real Estate",
            "industry": "real_estate",
            "business_location": "Miami, FL",
            "business_description": "Luxury waterfront condos",
        },
    )
    token = reg_resp.json()["token"]
    user_id = reg_resp.json()["user"]["business_id"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create 3 draft captions in repo
    for i in range(1, 4):
        c = CaptionDraft(
            id=f"real_cap_{i}",
            business_id=user_id,
            month="November",
            year=2026,
            week_number=i,
            suggested_date=f"2026-11-{i*7:02d}",
            platform="Instagram",
            caption_text=f"Tour this stunning penthouse #{i}!",
            hashtags=["#RealEstate", "#Penthouse"],
            concept_title=f"Property Tour {i}",
            source_type=CaptionSourceType.USER_EVENT,
            status=CaptionStatus.DRAFT,
            tone="Professional",
            voice="Aspirational",
        )
        test_repo.save_caption(user_id, c)

    # Call bulk approve
    bulk_resp = client.post(
        "/api/captions/bulk-status",
        headers=headers,
        json={"status": "approved", "month": "November", "year": 2026},
    )
    assert bulk_resp.status_code == 200
    data = bulk_resp.json()
    assert data["updated_count"] == 3

    # Verify all are now approved
    all_caps = test_repo.list_captions(user_id)
    assert all(c.status == CaptionStatus.APPROVED for c in all_caps)


# ============================================================================
# 6. HITL News Approval, Platform Selection & Blacklist
# ============================================================================
def test_news_approval_and_blacklist_workflow(client, test_repo):
    """Verify human approval generates captions for selected platforms and rejection blacklists."""
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "test_news_hitl@example.com",
            "password": "Password123!",
            "invitation_code": "PHASE2-TEST-KEY",
            "business_name": "Oak & Iron Salon",
            "industry": "beauty_salon",
            "business_location": "Austin, TX",
            "business_description": "Modern sustainable hair salon",
        },
    )
    token = reg_resp.json()["token"]
    user_id = reg_resp.json()["user"]["business_id"]
    headers = {"Authorization": f"Bearer {token}"}

    # Discover news and register with approval manager
    prof = test_repo.get_profile(user_id)
    news_svc = MockNewsDiscoveryService()
    articles = news_svc.discover_news(prof)
    assert len(articles) >= 2

    from app.planning.multi_tenant_approval import get_multi_tenant_approval_manager
    approval_mgr = get_multi_tenant_approval_manager()
    approval_mgr.register_articles(user_id, articles)

    article_to_approve = articles[0]
    article_to_reject = articles[1]

    # 1. Approve article
    app_resp = client.post(f"/api/news/{article_to_approve.id}/approve", headers=headers)
    assert app_resp.status_code == 200

    # 2. Select platforms (HITL modal submission)
    plat_resp = client.post(
        f"/api/news/{article_to_approve.id}/select-platforms",
        headers=headers,
        json={"platforms": ["Instagram", "Pinterest"]},
    )
    assert plat_resp.status_code == 200
    assert plat_resp.json()["article"]["approval_status"] == "approved"
    assert plat_resp.json()["article"]["selected_platforms"] == ["Instagram", "Pinterest"]

    # Verify generated captions have source_type APPROVED_NEWS
    caps = test_repo.list_captions(user_id)
    news_caps = [c for c in caps if c.source_type == CaptionSourceType.APPROVED_NEWS]
    assert len(news_caps) == 2
    platforms_generated = {c.platform for c in news_caps}
    assert platforms_generated == {"Instagram", "Pinterest"}

    # 3. Reject article (Blacklist)
    rej_resp = client.post(f"/api/news/{article_to_reject.id}/reject", headers=headers)
    assert rej_resp.status_code == 200
    assert rej_resp.json()["article"]["approval_status"] == "rejected"
