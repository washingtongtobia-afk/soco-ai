"""SoCo V4.2 API endpoints for Google Auth, Beta Waitlist, Onboarding, Library, News, and Observances."""

from __future__ import annotations

import calendar
import logging
import os
import re
import time
from collections import defaultdict
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator

from app.auth import get_auth_service, get_invitation_service
from app.auth.auth_interface import AuthUser
from app.auth.firebase_auth import get_firebase_web_config
from app.billing.spending_guard import get_spending_guard
from app.models.conversation import ChatMessage
from app.models.industry import IndustryType
from app.models.news import ArticleApprovalStatus
from app.models.profile import BusinessProfile, OnboardingInput
from app.news.news_service import get_news_discovery_service
from app.planning.calendar_service import (
    ObservanceItem,
    format_conversational_opening,
    get_current_month_info,
    get_month_observances,
)
from app.planning.caption_generator import get_caption_generator
from app.planning.multi_tenant_approval import get_multi_tenant_approval_manager
from app.storage.firestore_store import get_persistence_repository

logger = logging.getLogger(__name__)

v42_router = APIRouter()

# Simple in-memory rate limiter for public beta waitlist submissions (max 10 per 10 min per key)
_BETA_RATE_LIMIT: dict[str, list[float]] = defaultdict(list)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

CATEGORY_DISPLAY_MAP: dict[str, str] = {
    "industry_observance": "Industry specific",
    "federal_holiday": "National observance",
    "social_holiday": "Business & community",
}


def is_demo_user(user: AuthUser) -> bool:
    """Return True if user identity belongs to the isolated interactive demo tenant."""
    return user.email.endswith("@soco.local") or user.email.startswith("demo_")


def is_user_beta_authorized(user: AuthUser) -> bool:
    """Server-authoritative check of beta membership. Never trusts client flags."""
    if is_demo_user(user):
        return True
    repo = get_persistence_repository()
    # Preserve all existing accounts that already have a persisted profile
    if repo.exists(user.business_id):
        return True
    if hasattr(repo, "is_beta_approved") and repo.is_beta_approved(user.email):
        return True
    return False


def _enforce_beta_rate_limit(key: str) -> None:
    now = time.time()
    window = [ts for ts in _BETA_RATE_LIMIT[key] if now - ts < 600.0]
    if len(window) >= 10:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many beta access requests. Please try again in a few minutes.",
        )
    window.append(now)
    _BETA_RATE_LIMIT[key] = window


async def _resolve_authenticated_user(authorization: str = Header(None)) -> AuthUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header. Bearer token required.",
        )
    token = authorization.split(" ", 1)[1].strip()
    auth_svc = get_auth_service()
    try:
        user = auth_svc.verify_token(token)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {exc!s}",
        ) from exc
    if getattr(auth_svc, "is_live_firebase", False) and not is_user_beta_authorized(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is on the SoCo private beta waitlist and pending approval.",
        )
    return user


AUTH_USER_DEP = Depends(_resolve_authenticated_user)


# ============================================================================
# Schemas
# ============================================================================
class GoogleSignInRequest(BaseModel):
    id_token: str = Field(..., min_length=10)
    invitation_code: str | None = None


class BetaWaitlistRequest(BaseModel):
    email: str
    business_name: str | None = None
    industry: str | None = None
    notes: str | None = None


class BetaMemberAdminRequest(BaseModel):
    email: str
    notes: str | None = None


class OnboardingStepRequest(BaseModel):
    business_name: str = ""
    industry: IndustryType = IndustryType.CONSTRUCTION_CIVIL_ENGINEERING
    business_location: str = ""
    website: str = ""
    business_description: str = ""
    brand_voices: list[str] = Field(default_factory=list)
    custom_instructions: str = ""
    target_audience: str = ""
    preferred_platforms: list[str] = Field(default_factory=lambda: ["LinkedIn"])
    social_goals: list[str] = Field(default_factory=list)
    step: int = Field(default=0, ge=0, le=4)
    complete: bool = False

    @field_validator("industry", mode="before")
    @classmethod
    def parse_industry(cls, v: Any) -> IndustryType:
        if isinstance(v, IndustryType):
            return v
        return IndustryType.from_str(str(v))


class CreateMonthlySessionRequest(BaseModel):
    year: int = Field(..., ge=2020, le=2100)
    month: int = Field(..., ge=1, le=12)


class HolidayOfferActionRequest(BaseModel):
    action: Literal["accept", "decline"]


class AddToBoardRequest(BaseModel):
    week_number: int | None = Field(default=None, ge=1, le=5)


class NewsDiscoverRequest(BaseModel):
    topic: str | None = None
    max_results: int = Field(default=4, ge=1, le=6)


class NewsStatusUpdateRequest(BaseModel):
    status: Literal["pending", "approved", "rejected"]


class ObservanceSelectionInput(BaseModel):
    name: str
    day: int = Field(..., ge=1, le=31)
    date_str: str
    category: str = "social_holiday"
    description: str = ""


class GenerateObservancesRequest(BaseModel):
    year: int = Field(..., ge=2020, le=2100)
    month: int = Field(..., ge=1, le=12)
    observances: list[ObservanceSelectionInput] = Field(..., min_length=1, max_length=10)
    platforms: list[str] = Field(..., min_length=1, max_length=6)


# ============================================================================
# 1. Auth Config, Google Sign-In, Session & Beta Waitlist
# ============================================================================
@v42_router.get("/auth/config")
async def get_auth_config():
    """Return safe public authentication configuration for the V4.2 frontend."""
    auth_svc = get_auth_service()
    web_cfg = get_firebase_web_config()
    env_name = (os.environ.get("ENVIRONMENT") or os.environ.get("ENV") or "development").lower()
    is_strict_prod = env_name == "production" and os.environ.get("ALLOW_DEMO_LOGIN", "").lower() != "true"
    firebase_ready = bool(web_cfg and getattr(auth_svc, "is_live_firebase", False))
    return {
        "firebase_enabled": firebase_ready,
        "firebase_config": web_cfg if firebase_ready else None,
        "demo_enabled": not is_strict_prod,
        "environment": env_name,
    }


@v42_router.post("/auth/google")
async def google_sign_in(req: GoogleSignInRequest):
    """Verify Firebase Google Sign-In ID token and enforce server-side beta authorization."""
    auth_svc = get_auth_service()
    repo = get_persistence_repository()

    try:
        user = auth_svc.verify_google_id_token(req.id_token)
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(pe)) from pe
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Unable to verify Firebase Google token: {exc!s}",
        ) from exc

    # Optional beta invitation redemption during Google Sign-In
    if req.invitation_code and req.invitation_code.strip():
        inv_svc = get_invitation_service()
        if inv_svc.redeem_code(req.invitation_code.strip()):
            if hasattr(repo, "approve_beta_member"):
                repo.approve_beta_member(
                    email=user.email,
                    source="invitation",
                    uid=user.uid,
                    notes=f"Redeemed invitation code {req.invitation_code.strip().upper()}",
                )

    if not is_user_beta_authorized(user):
        entry = None
        if hasattr(repo, "register_beta_waitlist"):
            entry = repo.register_beta_waitlist(
                email=user.email,
                notes="Attempted Google Sign-In before beta approval",
            )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "beta_waitlist_pending",
                "authorized": False,
                "status": entry.status.value if entry else "pending",
                "email": user.email,
                "message": "Your Google account is verified, and you are on the SoCo private beta waitlist.",
            },
        )

    profile = repo.get_profile(user.business_id)
    last_active = repo.get_last_active_month(user.business_id) if hasattr(repo, "get_last_active_month") else None
    onboarding_done = bool(profile and getattr(profile, "onboarding_completed", True))
    onboarding_step = profile.onboarding_step if profile else 0

    return {
        "authorized": True,
        "user": user.model_dump(),
        "token": req.id_token.strip(),
        "profile": profile.model_dump() if profile else None,
        "onboarding_completed": onboarding_done,
        "onboarding_step": onboarding_step,
        "next_route": "/chat" if onboarding_done else "/onboarding",
        "last_active_month": {"year": last_active[0], "month": last_active[1]} if last_active else None,
    }


@v42_router.get("/auth/session")
async def get_auth_session(authorization: str = Header(None)):
    """Verify current Bearer token and return authenticated session state and routing target."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header.",
        )
    token = authorization.split(" ", 1)[1].strip()
    auth_svc = get_auth_service()
    try:
        user = auth_svc.verify_token(token)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    repo = get_persistence_repository()
    authorized = is_user_beta_authorized(user)
    profile = repo.get_profile(user.business_id) if authorized else None
    last_active = (
        repo.get_last_active_month(user.business_id)
        if authorized and hasattr(repo, "get_last_active_month")
        else None
    )
    onboarding_done = bool(profile and getattr(profile, "onboarding_completed", True))
    onboarding_step = profile.onboarding_step if profile else 0

    return {
        "user": user.model_dump(),
        "is_demo": is_demo_user(user),
        "authorized": authorized,
        "onboarding_completed": onboarding_done,
        "onboarding_step": onboarding_step,
        "profile": profile.model_dump() if profile else None,
        "last_active_month": {"year": last_active[0], "month": last_active[1]} if last_active else None,
    }


@v42_router.post("/beta/request")
async def request_beta_access(req: BetaWaitlistRequest, request: Request):
    """Persist a private beta waitlist registration in Firestore."""
    clean_email = req.email.strip()
    if not _EMAIL_RE.match(clean_email):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Please enter a valid email address.",
        )

    client_host = request.client.host if request.client else "unknown"
    _enforce_beta_rate_limit(f"ip:{client_host}")
    _enforce_beta_rate_limit(f"email:{clean_email.lower()}")

    repo = get_persistence_repository()
    entry = repo.register_beta_waitlist(
        email=clean_email,
        business_name=req.business_name.strip() if req.business_name else None,
        industry=req.industry.strip() if req.industry else None,
        notes=req.notes.strip() if req.notes else None,
    )
    msg = (
        "Your email is already approved for SoCo private beta. Sign in with Google to get started."
        if entry.status.value == "approved"
        else "You're on the SoCo private beta waitlist. We've saved your request and will notify you once your access is approved."
    )
    return {
        "entry": entry.model_dump(),
        "status": entry.status.value,
        "message": msg,
    }


@v42_router.get("/admin/beta")
async def list_admin_beta(user: AuthUser = AUTH_USER_DEP):
    """List beta waitlist requests and approved members (non-demo administrators only)."""
    if is_demo_user(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Demo accounts are restricted from beta membership management.",
        )
    repo = get_persistence_repository()
    return {
        "waitlist": [e.model_dump() for e in repo.list_beta_waitlist()],
        "members": [m.model_dump() for m in repo.list_beta_members()],
    }


@v42_router.post("/admin/beta/approve")
async def approve_admin_beta_member(
    req: BetaMemberAdminRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Approve an email for server-side beta membership."""
    if is_demo_user(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Demo accounts are restricted from beta membership management.",
        )
    if not _EMAIL_RE.match(req.email.strip()):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid email address.")
    repo = get_persistence_repository()
    member = repo.approve_beta_member(
        email=req.email.strip(),
        source="admin",
        notes=req.notes or f"Approved by {user.email}",
    )
    return {"member": member.model_dump(), "message": f"Approved beta access for {member.email}."}


@v42_router.post("/admin/beta/revoke")
async def revoke_admin_beta_member(
    req: BetaMemberAdminRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Revoke server-side beta membership for an email."""
    if is_demo_user(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Demo accounts are restricted from beta membership management.",
        )
    repo = get_persistence_repository()
    ok = repo.revoke_beta_member(req.email.strip())
    return {"revoked": ok, "email": req.email.strip()}


# ============================================================================
# 2. Business Onboarding (4-Step Persistence & Incomplete Recovery)
# ============================================================================
@v42_router.post("/business/onboarding")
async def save_onboarding_progress(
    req: OnboardingStepRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Persist partial or completed 4-step business onboarding to Firestore."""
    repo = get_persistence_repository()

    if req.complete:
        if len(req.business_name.strip()) < 2:
            raise HTTPException(status_code=422, detail="Business name (at least 2 characters) is required.")
        if len(req.business_location.strip()) < 2:
            raise HTTPException(status_code=422, detail="Business location is required.")
        if not req.brand_voices:
            raise HTTPException(status_code=422, detail="Select at least one brand voice.")
        if not req.preferred_platforms:
            raise HTTPException(status_code=422, detail="Select at least one social platform.")

    existing = repo.get_profile(user.business_id)
    description = req.business_description.strip() or (
        existing.business_description if existing else f"{req.business_name.strip() or 'Business'} in {req.business_location.strip() or 'local area'}"
    )
    if req.complete and len(description) < 10:
        description = f"{req.business_name.strip()} providing {req.industry.value.replace('_', ' ')} services in {req.business_location.strip()}."

    if existing:
        updated = repo.update_profile(
            user.business_id,
            {
                "business_name": req.business_name.strip() or existing.business_name,
                "industry": req.industry,
                "business_location": req.business_location.strip() or existing.business_location,
                "website": req.website.strip(),
                "business_description": description,
                "brand_voices": req.brand_voices,
                "custom_instructions": req.custom_instructions.strip(),
                "target_audience": req.target_audience.strip(),
                "preferred_platforms": req.preferred_platforms or existing.preferred_platforms,
                "social_goals": req.social_goals,
                "onboarding_completed": req.complete or existing.onboarding_completed,
                "onboarding_step": 4 if req.complete else req.step,
            },
        )
        return {
            "profile": updated.model_dump(),
            "onboarding_completed": updated.onboarding_completed,
            "onboarding_step": updated.onboarding_step,
        }

    onboarding_input = OnboardingInput(
        business_name=req.business_name.strip() or "New Business",
        industry=req.industry,
        business_description=description,
        business_location=req.business_location.strip() or "United States",
        preferred_platforms=req.preferred_platforms or ["LinkedIn"],
        website=req.website.strip(),
        brand_voices=req.brand_voices,
        custom_instructions=req.custom_instructions.strip(),
        target_audience=req.target_audience.strip(),
        social_goals=req.social_goals,
    )
    profile = BusinessProfile.create_from_onboarding(
        onboarding_input,
        business_id=user.business_id,
        onboarding_completed=req.complete,
        onboarding_step=4 if req.complete else req.step,
    )
    repo.save_profile(profile)
    return {
        "profile": profile.model_dump(),
        "onboarding_completed": profile.onboarding_completed,
        "onboarding_step": profile.onboarding_step,
    }


# ============================================================================
# 3. Monthly Sessions & Holiday Offer Flow
# ============================================================================
@v42_router.post("/conversations")
async def create_or_open_monthly_session(
    req: CreateMonthlySessionRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Create or open a monthly strategy session without duplicating existing months."""
    repo = get_persistence_repository()
    prof = repo.get_profile(user.business_id)
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business profile not found.")

    month_name = calendar.month_name[req.month]
    conv, created_new = repo.get_or_create_monthly_conversation(
        user.business_id, req.year, req.month, month_name
    )
    if created_new:
        welcome_msg = ChatMessage(
            id=f"msg_welcome_{req.year}_{req.month:02d}",
            conversation_id=conv.id,
            business_id=user.business_id,
            role="model",
            content=format_conversational_opening(month_name),
            card_type=None,
            card_data=None,
        )
        repo.append_message(user.business_id, req.year, req.month, welcome_msg)
        conv.messages.append(welcome_msg)

    return {
        "conversation": conv.model_dump(),
        "created_new": created_new,
    }


@v42_router.post("/conversations/{year}/{month}/holiday-offer")
async def respond_to_holiday_offer(
    year: int,
    month: int,
    req: HolidayOfferActionRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Record user response to the post-draft social media holiday offer."""
    if not (1 <= month <= 12):
        raise HTTPException(status_code=422, detail="Month must be between 1 and 12.")
    repo = get_persistence_repository()
    month_name = calendar.month_name[month]
    conv, _ = repo.get_or_create_monthly_conversation(user.business_id, year, month, month_name)

    if req.action == "accept":
        updated = repo.update_conversation_meta(
            user.business_id,
            year,
            month,
            holiday_offer_pending=False,
        )
        return {
            "conversation": updated.model_dump(),
            "action": "open_holidays",
            "next_route": "/month-observances",
        }

    updated = repo.update_conversation_meta(
        user.business_id,
        year,
        month,
        holiday_offer_pending=False,
        holiday_offer_dismissed=True,
    )
    decline_msg = ChatMessage(
        id=f"msg_holiday_decline_{year}_{month:02d}_{int(time.time() * 1000)}",
        conversation_id=conv.id,
        business_id=user.business_id,
        role="model",
        content="We'll continue with your business-focused strategy.",
    )
    repo.append_message(user.business_id, year, month, decline_msg)
    updated.messages.append(decline_msg)
    return {
        "conversation": updated.model_dump(),
        "message": decline_msg.model_dump(),
        "action": "declined",
    }


# ============================================================================
# 4. Saved Draft Captions Library & Strategy Board Sync
# ============================================================================
@v42_router.post("/captions/{caption_id}/save")
async def save_caption_to_library(
    caption_id: str,
    user: AuthUser = AUTH_USER_DEP,
):
    """Save a caption draft to the persistent Saved Draft Captions library."""
    repo = get_persistence_repository()
    try:
        updated = repo.save_caption_to_library(user.business_id, caption_id)
        return updated.model_dump()
    except KeyError as ke:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ke)) from ke


@v42_router.post("/captions/{caption_id}/add-to-board")
async def add_caption_to_strategy_board(
    caption_id: str,
    req: AddToBoardRequest | None = None,
    user: AuthUser = AUTH_USER_DEP,
):
    """Explicitly add a news, holiday, or library draft caption to the Strategy Board."""
    payload = req or AddToBoardRequest()
    repo = get_persistence_repository()
    try:
        updated = repo.add_caption_to_board(
            user.business_id, caption_id, week_number=payload.week_number
        )
        return updated.model_dump()
    except KeyError as ke:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ke)) from ke


@v42_router.post("/captions/{caption_id}/duplicate")
async def duplicate_saved_caption(
    caption_id: str,
    user: AuthUser = AUTH_USER_DEP,
):
    """Duplicate a caption in the Saved Draft Captions library as a fresh draft."""
    repo = get_persistence_repository()
    try:
        dup = repo.duplicate_caption(user.business_id, caption_id)
        return dup.model_dump()
    except KeyError as ke:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ke)) from ke


@v42_router.delete("/captions/{caption_id}")
async def delete_saved_caption(
    caption_id: str,
    user: AuthUser = AUTH_USER_DEP,
):
    """Delete a saved caption from the library (scoped strictly to authenticated tenant)."""
    repo = get_persistence_repository()
    deleted = repo.delete_caption(user.business_id, caption_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Caption not found.")
    return {"deleted": True, "caption_id": caption_id}


# ============================================================================
# 5. Live Verified Industry News Discovery & Status Management
# ============================================================================
@v42_router.post("/news/discover")
async def discover_live_industry_news(
    req: NewsDiscoverRequest | None = None,
    user: AuthUser = AUTH_USER_DEP,
):
    """Discover real, verified industry news articles via live Gemini Search grounding."""
    payload = req or NewsDiscoverRequest()
    repo = get_persistence_repository()
    prof = repo.get_profile(user.business_id)
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business profile not found.")

    guard = get_spending_guard()
    allowed, guard_reason = guard.can_proceed(user.business_id)
    if not allowed:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=guard_reason)

    discovery_svc = get_news_discovery_service()
    try:
        articles = discovery_svc.discover_news(
            prof,
            topic_filter=payload.topic.strip() if payload.topic else None,
            max_results=payload.max_results,
        )
    except Exception as exc:
        logger.warning("Live news discovery failed for %s: %s", user.business_id, exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Live verified news search is currently unavailable. "
                "Fictional prototype articles are never substituted for real news."
            ),
        ) from exc

    # Filter out any synthetic placeholder entries in live workflow and previously rejected articles
    verified_articles = [
        art
        for art in articles
        if not art.is_synthetic and not repo.is_article_rejected(user.business_id, art.id)
    ]

    approval_mgr = get_multi_tenant_approval_manager()
    if verified_articles:
        approval_mgr.register_articles(user.business_id, verified_articles)

    guard.record_usage(user.business_id, input_tokens=400, output_tokens=350)

    all_articles = repo.list_news(user.business_id)
    return {
        "discovered": [a.model_dump() for a in verified_articles],
        "articles": [a.model_dump() for a in all_articles],
        "count": len(verified_articles),
    }


@v42_router.post("/news/{article_id}/status")
async def update_news_article_status(
    article_id: str,
    req: NewsStatusUpdateRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Update article approval/skip state (Approve, Undo approval, Skip, Restore)."""
    repo = get_persistence_repository()
    status_map = {
        "pending": ArticleApprovalStatus.PENDING,
        "approved": ArticleApprovalStatus.APPROVED_AWAITING_PLATFORMS,
        "rejected": ArticleApprovalStatus.REJECTED,
    }
    try:
        updated = repo.set_news_article_status(user.business_id, article_id, status_map[req.status])
        return {"article": updated.model_dump()}
    except KeyError as ke:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ke)) from ke


# ============================================================================
# 6. Social Media Holiday Selection (Verified Calendar Observances)
# ============================================================================
@v42_router.get("/observances")
async def list_month_observances_endpoint(
    year: int | None = None,
    month: int | None = None,
    category: str | None = None,
    user: AuthUser = AUTH_USER_DEP,
):
    """Return verified observances tailored to business industry, location, month, and year."""
    repo = get_persistence_repository()
    prof = repo.get_profile(user.business_id)
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business profile not found.")

    curr_year, curr_month, _ = get_current_month_info()
    target_year = year or curr_year
    target_month = month or curr_month
    if not (1 <= target_month <= 12):
        raise HTTPException(status_code=422, detail="Month must be between 1 and 12.")

    month_name = calendar.month_name[target_month]
    month_abbr = calendar.month_abbr[target_month].upper()
    raw_observances = get_month_observances(target_year, target_month, prof.industry)

    items: list[dict[str, Any]] = []
    for obs in raw_observances:
        display_category = CATEGORY_DISPLAY_MAP.get(obs.category, "Business & community")
        if category and category != "All" and display_category.lower() != category.lower():
            continue
        angle = f"{obs.description}. Tailor this for {prof.business_name}'s audience in {prof.business_location}."
        items.append(
            {
                "name": obs.name,
                "category": obs.category,
                "category_label": display_category,
                "month": obs.month,
                "month_abbr": month_abbr,
                "day": obs.day,
                "date_str": obs.date_str,
                "description": obs.description,
                "suggested_angle": angle,
            }
        )

    return {
        "year": target_year,
        "month": target_month,
        "month_name": month_name,
        "industry": prof.industry.value,
        "location": prof.business_location,
        "categories": ["All", "Industry specific", "National observance", "Business & community"],
        "observances": items,
    }


@v42_router.post("/observances/generate")
async def generate_selected_observance_captions(
    req: GenerateObservancesRequest,
    user: AuthUser = AUTH_USER_DEP,
):
    """Generate draft captions strictly for user-selected observances and platforms."""
    repo = get_persistence_repository()
    prof = repo.get_profile(user.business_id)
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business profile not found.")

    guard = get_spending_guard()
    allowed, guard_reason = guard.can_proceed(user.business_id)
    if not allowed:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=guard_reason)

    month_name = calendar.month_name[req.month]
    obs_items = [
        ObservanceItem(
            name=o.name,
            category=o.category,
            month=req.month,
            day=o.day,
            date_str=o.date_str,
            description=o.description or f"{o.name} observance",
        )
        for o in req.observances
    ]

    caption_gen = get_caption_generator()
    created = caption_gen.generate_observance_captions(
        profile=prof,
        year=req.year,
        month=req.month,
        month_name=month_name,
        observances=obs_items,
        platforms=req.platforms,
        in_strategy_board=False,
    )

    approval_mgr = get_multi_tenant_approval_manager()
    for cap in created:
        repo.save_caption(user.business_id, cap)
    approval_mgr.register_captions(user.business_id, created)

    # Record selected observance names on the monthly session
    conv, _ = repo.get_or_create_monthly_conversation(user.business_id, req.year, req.month, month_name)
    existing_names = list(conv.selected_observances)
    for o in obs_items:
        if o.name not in existing_names:
            existing_names.append(o.name)
    if hasattr(repo, "update_conversation_meta"):
        repo.update_conversation_meta(
            user.business_id,
            req.year,
            req.month,
            selected_observances=existing_names,
            holiday_offer_pending=False,
        )

    guard.record_usage(
        user.business_id,
        input_tokens=max(150, len(created) * 180),
        output_tokens=max(120, len(created) * 160),
    )

    return {
        "captions": [c.model_dump() for c in created],
        "count": len(created),
        "message": f"Generated {len(created)} observance draft caption(s). Review and add any you'd like to your Strategy Board.",
    }
