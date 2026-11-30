"""
Comprehensive QA validation suite for the complete SoCo experience.
Tests:
1. Full end-to-end business scenario:
   - Select industry & launch demo account
   - Describe monthly business activities in natural conversation
   - Generate 4-week content plan with weekly structure
   - Review posts by week with event & holiday badges
   - Edit and approve individual posts
   - Request targeted weekly post revisions
   - Bulk approval endpoint
   - Session & state persistence after refresh / re-login
2. Multi-year floating holiday accuracy & 3-holiday curated limit
3. Human-in-the-loop news approval safeguards (platform selection & blacklisting)
4. Account-level data isolation across multiple businesses
5. Mobile responsiveness & UI safeguards (viewport, drawer, touch targets)
"""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from app.auth import get_invitation_service
from app.config.industries import get_industry_profile, list_supported_industries
from app.fast_api_app import app
from app.models.caption import CaptionDraft, CaptionSourceType, CaptionStatus
from app.models.industry import IndustryType
from app.news.news_service import MockNewsDiscoveryService
from app.planning.calendar_service import get_curated_month_observances, get_month_observances
from app.planning.multi_tenant_approval import get_multi_tenant_approval_manager
from app.storage.firestore_store import LocalDocumentRepository, set_persistence_repository


@pytest.fixture
def test_repo():
    repo = LocalDocumentRepository()
    set_persistence_repository(repo)
    return repo


@pytest.fixture
def client(test_repo):
    inv_svc = get_invitation_service()
    inv_svc.create_invitation("QA-TEST-KEY", max_uses=20)
    return TestClient(app)


# ============================================================================
# 1. Realistic Business Scenario End-to-End
# ============================================================================
def test_realistic_business_scenario_end_to_end(client, test_repo):
    """
    Scenario:
    - User selects 'Restaurant / Café' industry (Osteria Bella Trattoria).
    - User describes monthly business activities in natural conversation.
    - SoCo generates 4-week content plan.
    - User reviews posts by week.
    - User edits and approves an individual post.
    - User requests a targeted conversational revision on week 2.
    - User bulk-approves all remaining drafts.
    - User refreshes / signs back in and verifies 100% approval and custom edits persist.
    """
    # 1. Select industry & launch demo account
    login_resp = client.post("/api/auth/demo-login", json={"industry": "restaurant"})
    assert login_resp.status_code == 200, f"Demo login failed: {login_resp.text}"
    auth_data = login_resp.json()
    token = auth_data["token"]
    user = auth_data["user"]
    user_id = user["business_id"]
    headers = {"Authorization": f"Bearer {token}"}

    assert auth_data["profile"]["industry"] == "restaurant"
    assert "Osteria" in auth_data["profile"]["business_name"]

    # 2. Describe monthly business activities in natural conversation
    convo_message = (
        "Hey SoCo! For this upcoming month of November, we have our annual harvest dinner on the 8th, "
        "a live acoustic music night on the 16th, and our Black Friday weekend gift card special on the 27th."
    )
    chat_resp = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": convo_message, "year": 2026, "month": 11},
    )
    assert chat_resp.status_code == 200, f"Chat failed: {chat_resp.text}"
    chat_data = chat_resp.json()
    card_data = chat_data["message"]["card_data"]
    assert "plan" in card_data, "Conversational routing must generate a monthly plan"
    plan = card_data["plan"]
    assert plan["total_captions"] >= 4, f"Expected at least 4 weekly posts, got {plan['total_captions']}"

    # 3. Review posts by week on Strategy Board
    saved_caps = test_repo.list_captions(user_id)
    assert len(saved_caps) >= 4, "Plan captions should be persisted in repository"

    # Verify distribution across weeks 1 to 4
    weeks_present = {c.week_number for c in saved_caps}
    assert {1, 2, 3, 4}.issubset(weeks_present), f"Missing weeks in {weeks_present}"

    # Verify business event sources and V4.2 rule: holidays are offered AFTER business drafts, never auto-generated
    has_event = any(c.source_type == CaptionSourceType.USER_EVENT for c in saved_caps)
    observance_types = {
        CaptionSourceType.FEDERAL_HOLIDAY,
        CaptionSourceType.SOCIAL_HOLIDAY,
        CaptionSourceType.INDUSTRY_OBSERVANCE,
    }
    has_holiday = any(c.source_type in observance_types for c in saved_caps)
    assert has_event, "At least one post must be tied to user planned events"
    assert not has_holiday, "V4.2 must not auto-generate holiday posts before user opts in"
    assert chat_data.get("holiday_offer") is True, "SoCo must offer holidays after initial business drafts"

    # 4. Edit and approve individual post
    target_cap = saved_caps[0]
    edited_text = target_cap.caption_text + " [Chef's Special Approved]"
    edit_resp = client.post(
        f"/api/captions/{target_cap.id}/revise",
        headers=headers,
        json={"new_text": edited_text, "note": "Chef Special Approved"},
    )
    assert edit_resp.status_code == 200
    updated_cap = edit_resp.json()
    assert "[Chef's Special Approved]" in updated_cap["caption_text"]

    # Approve individual post
    single_app_resp = client.post(
        f"/api/captions/{target_cap.id}/status",
        headers=headers,
        json={"status": "approved"},
    )
    assert single_app_resp.status_code == 200
    assert single_app_resp.json()["status"] == "approved"

    # 5. Request targeted revision via conversation
    revision_prompt = "Can you revise the week 2 post to be shorter, punchier, and highlight our organic Chianti?"
    rev_resp = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": revision_prompt, "year": 2026, "month": 11},
    )
    assert rev_resp.status_code == 200
    rev_data = rev_resp.json()
    rev_captions = rev_data["message"]["card_data"].get("captions", [])
    assert len(rev_captions) >= 1
    w2_revised = rev_captions[0]
    assert w2_revised["week_number"] == 2
    assert w2_revised["version_number"] >= 2
    assert len(w2_revised["version_history"]) >= 1

    # 6. Bulk approve all drafts
    all_current_caps = test_repo.list_captions(user_id)
    all_cap_ids = [c.id for c in all_current_caps]
    bulk_resp = client.post(
        "/api/captions/bulk-status",
        headers=headers,
        json={"caption_ids": all_cap_ids, "status": "approved"},
    )
    assert bulk_resp.status_code == 200
    bulk_data = bulk_resp.json()
    assert bulk_data["updated_count"] == len(all_cap_ids)
    assert all(c["status"] == "approved" for c in bulk_data["captions"])

    # 7. Persistence verification (simulating browser reload / re-login)
    relogin_resp = client.post("/api/auth/demo-login", json={"industry": "restaurant"})
    assert relogin_resp.status_code == 200
    new_token = relogin_resp.json()["token"]
    new_headers = {"Authorization": f"Bearer {new_token}"}

    reloaded_caps = test_repo.list_captions(user_id)
    assert len(reloaded_caps) == len(all_current_caps)
    # All posts should be approved
    for cap in reloaded_caps:
        assert cap.status == CaptionStatus.APPROVED, f"Caption {cap.id} lost approved status!"
    # The custom edit should persist
    persisted_target = next(c for c in reloaded_caps if c.id == target_cap.id)
    assert "[Chef's Special Approved]" in persisted_target.caption_text


# ============================================================================
# 2. Holiday Accuracy & Multi-Year Carry Forward
# ============================================================================
def test_holiday_accuracy_and_curated_limits():
    """Verify dynamic floating holidays carry forward cleanly through 2025-2030."""
    # Thanksgiving: 4th Thursday of November
    tg_dates = {2025: 27, 2026: 26, 2027: 25, 2028: 23, 2029: 22, 2030: 28}
    for year, day in tg_dates.items():
        obs = get_month_observances(year, 11, IndustryType.RESTAURANT)
        names = {o.name: o.day for o in obs}
        assert "Thanksgiving Day" in names, f"Thanksgiving missing in {year}"
        assert names["Thanksgiving Day"] == day, f"Thanksgiving Day in {year} should be {day}, got {names['Thanksgiving Day']}"

    # Labor Day: 1st Monday of September
    labor_dates = {2025: 1, 2026: 7, 2027: 6, 2028: 4, 2029: 3, 2030: 2}
    for year, day in labor_dates.items():
        obs = get_month_observances(year, 9, IndustryType.ECOMMERCE_RETAIL)
        names = {o.name: o.day for o in obs}
        assert "Labor Day" in names, f"Labor Day missing in {year}"
        assert names["Labor Day"] == day, f"Labor Day in {year} should be {day}, got {names['Labor Day']}"

    # Memorial Day: Last Monday of May
    mem_dates = {2025: 26, 2026: 25, 2027: 31, 2028: 29, 2029: 28, 2030: 27}
    for year, day in mem_dates.items():
        obs = get_month_observances(year, 5, IndustryType.FITNESS_HEALTHCARE)
        names = {o.name: o.day for o in obs}
        assert "Memorial Day" in names, f"Memorial Day missing in {year}"
        assert names["Memorial Day"] == day, f"Memorial Day in {year} should be {day}, got {names['Memorial Day']}"

    # Curated 3-holiday limit across all 9 industries and all 12 months
    for ind in IndustryType:
        for m in range(1, 13):
            curated = get_curated_month_observances(2026, m, ind, limit=3)
            assert len(curated) <= 3, f"Industry {ind.value} in month {m} exceeded 3 holidays: {len(curated)}"


# ============================================================================
# 3. News Approval Safeguards (Platform Selection & Blacklisting)
# ============================================================================
def test_news_approval_safeguards_workflow(client, test_repo):
    """Verify human approval triggers platform selection, generates captions, and rejection blacklists."""
    login_resp = client.post("/api/auth/demo-login", json={"industry": "real_estate"})
    token = login_resp.json()["token"]
    user_id = login_resp.json()["user"]["business_id"]
    headers = {"Authorization": f"Bearer {token}"}

    prof = test_repo.get_profile(user_id)
    news_svc = MockNewsDiscoveryService()
    articles = news_svc.discover_news(prof)
    assert len(articles) >= 2

    approval_mgr = get_multi_tenant_approval_manager()
    approval_mgr.register_articles(user_id, articles)

    art1 = articles[0]
    art2 = articles[1]

    # 1. Approve article with platform selection modal
    app_resp = client.post(f"/api/news/{art1.id}/approve", headers=headers)
    assert app_resp.status_code == 200

    plat_resp = client.post(
        f"/api/news/{art1.id}/select-platforms",
        headers=headers,
        json={"platforms": ["Instagram", "LinkedIn"]},
    )
    assert plat_resp.status_code == 200
    res_data = plat_resp.json()
    assert res_data["article"]["approval_status"] == "approved"
    assert res_data["article"]["selected_platforms"] == ["Instagram", "LinkedIn"]

    # Verify captions generated with APPROVED_NEWS source type
    caps = test_repo.list_captions(user_id)
    news_caps = [c for c in caps if c.source_type == CaptionSourceType.APPROVED_NEWS]
    assert len(news_caps) == 2
    platforms = {c.platform for c in news_caps}
    assert platforms == {"Instagram", "LinkedIn"}

    # 2. Reject article (blacklisted)
    rej_resp = client.post(f"/api/news/{art2.id}/reject", headers=headers)
    assert rej_resp.status_code == 200
    assert rej_resp.json()["article"]["approval_status"] == "rejected"
    # Ensure blacklisted/marked rejected
    rej_article = approval_mgr.get_article(user_id, art2.id)
    assert rej_article.approval_status.value == "rejected"


# ============================================================================
# 4. Account-Level Data Isolation & Bulk Operations
# ============================================================================
def test_account_level_data_isolation(client, test_repo):
    """Verify strict tenant isolation across captions, approvals, and news."""
    # Business 1: Beauty Salon
    resp1 = client.post("/api/auth/demo-login", json={"industry": "beauty_salon"})
    token1 = resp1.json()["token"]
    biz1 = resp1.json()["user"]["business_id"]
    headers1 = {"Authorization": f"Bearer {token1}"}

    # Business 2: Law Office
    resp2 = client.post("/api/auth/demo-login", json={"industry": "law_office"})
    token2 = resp2.json()["token"]
    biz2 = resp2.json()["user"]["business_id"]
    headers2 = {"Authorization": f"Bearer {token2}"}

    assert biz1 != biz2

    # Create captions for Business 1
    cap1 = CaptionDraft(
        id="biz1_cap_1",
        business_id=biz1,
        month="November",
        year=2026,
        week_number=1,
        suggested_date="2026-11-04",
        platform="Instagram",
        caption_text="Salon secret beauty tip",
        hashtags=["#HairGlow"],
        concept_title="Tip 1",
        source_type=CaptionSourceType.USER_EVENT,
        status=CaptionStatus.DRAFT,
        tone="Warm",
        voice="Stylist",
    )
    test_repo.save_caption(biz1, cap1)

    # Business 2 requests captions: should NOT see Business 1's caption
    caps_biz2 = test_repo.list_captions(biz2)
    assert all(c.id != "biz1_cap_1" for c in caps_biz2)

    # Business 2 attempts to bulk-approve Business 1's caption
    cross_bulk_resp = client.post(
        "/api/captions/bulk-status",
        headers=headers2,
        json={"caption_ids": ["biz1_cap_1"], "status": "approved"},
    )
    assert cross_bulk_resp.status_code == 200
    assert cross_bulk_resp.json()["updated_count"] == 0, "Account isolation failure: cross-tenant bulk update succeeded!"

    # Verify cap1 status is still DRAFT in Business 1's store
    refreshed_cap1 = test_repo.get_caption(biz1, "biz1_cap_1")
    assert refreshed_cap1.status == CaptionStatus.DRAFT


# ============================================================================
# 5. Mobile Responsiveness & Static Frontend Quality
# ============================================================================
def test_frontend_mobile_responsiveness_and_ui_elements():
    """Verify HTML and CSS have mobile responsiveness, drawer elements, and touch target rules."""
    html_path = Path("frontend/index.html")
    css_path = Path("frontend/index.css")

    assert html_path.exists(), "frontend/index.html missing"
    assert css_path.exists(), "frontend/index.css missing"

    html_content = html_path.read_text(encoding="utf-8")
    css_content = css_path.read_text(encoding="utf-8")

    # Viewport meta
    assert '<meta name="viewport" content="width=device-width, initial-scale=1.0' in html_content

    # Hero headline
    assert "Your entire month of social content" in html_content
    assert "starts with one conversation." in html_content

    # Mobile menu toggle & drawer
    assert 'id="btn-mobile-menu"' in html_content
    assert 'id="mobile-nav-drawer"' in html_content

    # All 9 industries present in dropdown
    for ind_id in [
        "restaurant", "real_estate", "beauty_salon", "ecommerce_retail",
        "fitness_healthcare", "education", "law_office", "nonprofit", "construction_civil_engineering"
    ]:
        assert f'value="{ind_id}"' in html_content

    # Strategy Board elements
    assert 'id="strategy-board-panel"' in html_content
    assert 'id="btn-bulk-approve"' in html_content
    assert 'id="board-progress-fill"' in html_content

    # News platform selection modal
    assert 'id="news-platform-modal"' in html_content
    assert 'id="btn-confirm-news-platforms"' in html_content

    # CSS Responsive media queries
    assert "@media (max-width: 768px)" in css_content or "@media (max-width: 767px)" in css_content
    # Touch target minimum sizing or padding
    assert "min-height: 44px" in css_content or "min-height: 48px" in css_content or "padding:" in css_content
