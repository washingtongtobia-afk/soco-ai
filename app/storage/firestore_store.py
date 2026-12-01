"""Firestore persistence implementation and local document repository."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
import os
import threading
import uuid
from typing import Any

from app.models.beta import BetaMember, BetaStatus, BetaWaitlistEntry
from app.models.caption import CaptionDraft, CaptionStatus
from app.models.conversation import ChatMessage, MonthlyConversation
from app.models.news import ArticleApprovalStatus, NewsArticle
from app.models.notification import InAppNotification, NotificationPreferences
from app.models.profile import BusinessProfile
from app.storage.repository_interface import BasePersistenceRepository

logger = logging.getLogger(__name__)


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def _load_env_beta_allowlist() -> set[str]:
    raw = os.environ.get("SOCO_BETA_ALLOWLIST_EMAILS", "").strip()
    if not raw:
        return set()
    return {_normalize_email(e) for e in raw.split(",") if e.strip()}


class LocalDocumentRepository(BasePersistenceRepository):
    """Thread-safe document repository modeling Firestore collections locally.

    Partitions all records strictly by business_id to guarantee multi-tenant isolation
    during local development and testing without provisioning cloud resources.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._profiles: dict[str, BusinessProfile] = {}
        self._conversations: dict[str, dict[str, MonthlyConversation]] = {}
        self._captions: dict[str, dict[str, CaptionDraft]] = {}
        self._news: dict[str, dict[str, NewsArticle]] = {}
        self._rejected_news_ids: dict[str, set[str]] = {}
        self._preferences: dict[str, NotificationPreferences] = {}
        self._notifications: dict[str, list[InAppNotification]] = {}
        self._beta_waitlist: dict[str, BetaWaitlistEntry] = {}
        self._beta_members: dict[str, BetaMember] = {}

    # 1. Profiles
    def get_profile(self, business_id: str) -> BusinessProfile | None:
        with self._lock:
            prof = self._profiles.get(business_id)
            return prof.model_copy(deep=True) if prof else None

    def save_profile(self, profile: BusinessProfile) -> None:
        with self._lock:
            self._profiles[profile.business_id] = profile.model_copy(deep=True)

    def update_profile(self, business_id: str, updates: dict) -> BusinessProfile:
        with self._lock:
            prof = self._profiles.get(business_id)
            if not prof:
                raise KeyError(f"Business profile '{business_id}' does not exist.")
            prof.update(**updates)
            return prof.model_copy(deep=True)

    def exists(self, business_id: str) -> bool:
        with self._lock:
            return business_id in self._profiles

    def delete_profile(self, business_id: str) -> bool:
        with self._lock:
            return self._profiles.pop(business_id, None) is not None

    # 2. Conversations
    def _conv_id(self, business_id: str, year: int, month: int) -> str:
        return f"conv_{business_id}_{year}_{month:02d}"

    def get_or_create_monthly_conversation(
        self,
        business_id: str,
        year: int,
        month: int,
        month_name: str,
    ) -> tuple[MonthlyConversation, bool]:
        with self._lock:
            cid = self._conv_id(business_id, year, month)
            biz_convs = self._conversations.setdefault(business_id, {})
            if cid in biz_convs:
                return biz_convs[cid].model_copy(deep=True), False
            conv = MonthlyConversation(
                id=cid,
                business_id=business_id,
                year=year,
                month=month,
                month_name=month_name,
            )
            biz_convs[cid] = conv
            return conv.model_copy(deep=True), True

    def get_monthly_conversation(
        self,
        business_id: str,
        year: int,
        month: int,
    ) -> MonthlyConversation | None:
        with self._lock:
            cid = self._conv_id(business_id, year, month)
            conv = self._conversations.get(business_id, {}).get(cid)
            return conv.model_copy(deep=True) if conv else None

    def list_monthly_conversations(self, business_id: str) -> list[MonthlyConversation]:
        with self._lock:
            convs = [c.model_copy(deep=True) for c in self._conversations.get(business_id, {}).values()]
            convs.sort(key=lambda c: (c.year, c.month), reverse=True)
            return convs

    def append_message(
        self,
        business_id: str,
        year: int,
        month: int,
        message: ChatMessage,
    ) -> None:
        with self._lock:
            cid = self._conv_id(business_id, year, month)
            biz_convs = self._conversations.setdefault(business_id, {})
            conv = biz_convs.get(cid)
            if not conv:
                conv = MonthlyConversation(
                    id=cid,
                    business_id=business_id,
                    year=year,
                    month=month,
                    month_name="",
                )
                biz_convs[cid] = conv
            conv.messages.append(message)
            conv.updated_at = datetime.now(timezone.utc).isoformat()

    def update_conversation_meta(
        self,
        business_id: str,
        year: int,
        month: int,
        **kwargs: Any,
    ) -> MonthlyConversation:
        with self._lock:
            cid = self._conv_id(business_id, year, month)
            conv = self._conversations.get(business_id, {}).get(cid)
            if not conv:
                raise KeyError(f"Conversation '{cid}' for business '{business_id}' not found.")
            for key, val in kwargs.items():
                if hasattr(conv, key) and val is not None:
                    setattr(conv, key, val)
            conv.updated_at = datetime.now(timezone.utc).isoformat()
            return conv.model_copy(deep=True)

    def get_last_active_month(self, business_id: str) -> tuple[int, int] | None:
        convs = self.list_monthly_conversations(business_id)
        if not convs:
            return None
        latest = max(convs, key=lambda c: (c.updated_at, c.year, c.month))
        return latest.year, latest.month

    # 3. Captions
    def save_caption(self, business_id: str, caption: CaptionDraft) -> None:
        with self._lock:
            cap_copy = caption.model_copy(deep=True)
            cap_copy.business_id = business_id
            biz_caps = self._captions.setdefault(business_id, {})
            biz_caps[cap_copy.id] = cap_copy

    def get_caption(self, business_id: str, caption_id: str) -> CaptionDraft | None:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            return cap.model_copy(deep=True) if cap else None

    def list_captions(
        self,
        business_id: str,
        month: str | None = None,
        year: int | None = None,
        board_only: bool = False,
        saved_only: bool = False,
    ) -> list[CaptionDraft]:
        with self._lock:
            caps = [c.model_copy(deep=True) for c in self._captions.get(business_id, {}).values()]
            if month:
                caps = [c for c in caps if c.month.lower() == month.lower()]
            if year:
                caps = [c for c in caps if c.year == year]
            if board_only:
                caps = [c for c in caps if c.in_strategy_board]
            if saved_only:
                caps = [c for c in caps if c.saved_to_library]
            caps.sort(key=lambda c: (c.year, c.week_number, c.created_at))
            return caps

    def update_caption_revision(
        self,
        business_id: str,
        caption_id: str,
        new_text: str,
        new_hashtags: list[str] | None = None,
        note: str | None = None,
    ) -> CaptionDraft:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            if not cap:
                raise KeyError(f"Caption '{caption_id}' for business '{business_id}' not found.")
            cap.save_revision(new_text=new_text, new_hashtags=new_hashtags, note=note)
            return cap.model_copy(deep=True)

    def restore_caption_version(
        self,
        business_id: str,
        caption_id: str,
        target_version: int,
    ) -> CaptionDraft:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            if not cap:
                raise KeyError(f"Caption '{caption_id}' for business '{business_id}' not found.")
            restored = cap.restore_version(target_version)
            if not restored:
                raise ValueError(f"Version {target_version} does not exist in history for caption '{caption_id}'.")
            return cap.model_copy(deep=True)

    def update_caption_status(
        self,
        business_id: str,
        caption_id: str,
        status: CaptionStatus,
    ) -> CaptionDraft:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            if not cap:
                raise KeyError(f"Caption '{caption_id}' for business '{business_id}' not found.")
            cap.status = status
            cap.updated_at = datetime.now(timezone.utc).isoformat()
            return cap.model_copy(deep=True)

    def bulk_update_caption_status(
        self,
        business_id: str,
        status: CaptionStatus,
        caption_ids: list[str] | None = None,
        month: str | None = None,
        year: int | None = None,
    ) -> list[CaptionDraft]:
        with self._lock:
            caps = self._captions.get(business_id, {})
            updated = []
            now_str = datetime.now(timezone.utc).isoformat()
            for cid, cap in caps.items():
                if caption_ids is not None and cid not in caption_ids:
                    continue
                if month is not None and cap.month.lower() != month.lower():
                    continue
                if year is not None and cap.year != year:
                    continue
                cap.status = status
                cap.updated_at = now_str
                updated.append(cap.model_copy(deep=True))
            return updated

    def save_caption_to_library(self, business_id: str, caption_id: str) -> CaptionDraft:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            if not cap:
                raise KeyError(f"Caption '{caption_id}' for business '{business_id}' not found.")
            cap.saved_to_library = True
            cap.updated_at = datetime.now(timezone.utc).isoformat()
            return cap.model_copy(deep=True)

    def add_caption_to_board(
        self,
        business_id: str,
        caption_id: str,
        week_number: int | None = None,
    ) -> CaptionDraft:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            if not cap:
                raise KeyError(f"Caption '{caption_id}' for business '{business_id}' not found.")
            cap.in_strategy_board = True
            if week_number is not None and 1 <= week_number <= 5:
                cap.week_number = week_number
            cap.updated_at = datetime.now(timezone.utc).isoformat()
            return cap.model_copy(deep=True)

    def duplicate_caption(self, business_id: str, caption_id: str) -> CaptionDraft:
        with self._lock:
            cap = self._captions.get(business_id, {}).get(caption_id)
            if not cap:
                raise KeyError(f"Caption '{caption_id}' for business '{business_id}' not found.")
            now_str = datetime.now(timezone.utc).isoformat()
            new_cap = cap.model_copy(deep=True)
            new_cap.id = f"cap_{uuid.uuid4().hex[:8]}"
            new_cap.concept_title = f"{cap.concept_title} (copy)"
            new_cap.status = CaptionStatus.DRAFT
            new_cap.saved_to_library = True
            new_cap.in_strategy_board = False
            new_cap.origin_caption_id = cap.id
            new_cap.current_version = 1
            new_cap.version_history = []
            new_cap.created_at = now_str
            new_cap.updated_at = now_str
            self._captions.setdefault(business_id, {})[new_cap.id] = new_cap
            return new_cap.model_copy(deep=True)

    def delete_caption(self, business_id: str, caption_id: str) -> bool:
        with self._lock:
            biz_caps = self._captions.get(business_id, {})
            cap = biz_caps.get(caption_id)
            if not cap:
                return False
            # If the caption is also on the Strategy Board, remove it from saved library first
            # unless it's not on the board, in which case delete the record completely.
            if cap.in_strategy_board and cap.saved_to_library:
                cap.saved_to_library = False
                cap.updated_at = datetime.now(timezone.utc).isoformat()
                return True
            del biz_caps[caption_id]
            return True

    # 4. News Articles
    def save_discovered_news(self, business_id: str, articles: list[NewsArticle]) -> None:
        with self._lock:
            biz_news = self._news.setdefault(business_id, {})
            rejected = self._rejected_news_ids.setdefault(business_id, set())
            for art in articles:
                if art.id in rejected:
                    continue
                art_copy = art.model_copy(deep=True)
                art_copy.business_id = business_id
                if art_copy.id in biz_news:
                    # Preserve user approval state if already discovered
                    art_copy.approval_status = biz_news[art_copy.id].approval_status
                    art_copy.selected_platforms = biz_news[art_copy.id].selected_platforms
                    art_copy.caption_generated = biz_news[art_copy.id].caption_generated
                biz_news[art_copy.id] = art_copy

    def list_news(
        self,
        business_id: str,
        status: ArticleApprovalStatus | None = None,
    ) -> list[NewsArticle]:
        with self._lock:
            arts = [a.model_copy(deep=True) for a in self._news.get(business_id, {}).values()]
            if status is not None:
                arts = [a for a in arts if a.approval_status == status]
            return arts

    def get_news_article(self, business_id: str, article_id: str) -> NewsArticle | None:
        with self._lock:
            art = self._news.get(business_id, {}).get(article_id)
            return art.model_copy(deep=True) if art else None

    def approve_news_article(self, business_id: str, article_id: str) -> NewsArticle:
        with self._lock:
            art = self._news.get(business_id, {}).get(article_id)
            if not art:
                raise KeyError(f"News article '{article_id}' for business '{business_id}' not found.")
            art.approval_status = ArticleApprovalStatus.APPROVED_AWAITING_PLATFORMS
            self._rejected_news_ids.get(business_id, set()).discard(article_id)
            return art.model_copy(deep=True)

    def set_article_platforms(
        self,
        business_id: str,
        article_id: str,
        platforms: list[str],
    ) -> NewsArticle:
        with self._lock:
            art = self._news.get(business_id, {}).get(article_id)
            if not art:
                raise KeyError(f"News article '{article_id}' for business '{business_id}' not found.")
            art.selected_platforms = platforms
            art.approval_status = ArticleApprovalStatus.APPROVED
            art.caption_generated = True
            return art.model_copy(deep=True)

    def reject_news_article(self, business_id: str, article_id: str) -> NewsArticle:
        with self._lock:
            art = self._news.get(business_id, {}).get(article_id)
            if not art:
                raise KeyError(f"News article '{article_id}' for business '{business_id}' not found.")
            art.approval_status = ArticleApprovalStatus.REJECTED
            self._rejected_news_ids.setdefault(business_id, set()).add(article_id)
            return art.model_copy(deep=True)

    def set_news_article_status(
        self,
        business_id: str,
        article_id: str,
        status: ArticleApprovalStatus,
    ) -> NewsArticle:
        with self._lock:
            art = self._news.get(business_id, {}).get(article_id)
            if not art:
                raise KeyError(f"News article '{article_id}' for business '{business_id}' not found.")
            art.approval_status = status
            if status == ArticleApprovalStatus.REJECTED:
                self._rejected_news_ids.setdefault(business_id, set()).add(article_id)
            else:
                self._rejected_news_ids.get(business_id, set()).discard(article_id)
            return art.model_copy(deep=True)

    def is_article_rejected(self, business_id: str, article_id: str) -> bool:
        with self._lock:
            return article_id in self._rejected_news_ids.get(business_id, set())

    def is_article_known(self, business_id: str, article_id: str) -> bool:
        with self._lock:
            return (
                article_id in self._news.get(business_id, {})
                or article_id in self._rejected_news_ids.get(business_id, set())
            )

    # 5. Notifications
    def get_notification_preferences(self, business_id: str) -> NotificationPreferences:
        with self._lock:
            prefs = self._preferences.get(business_id)
            if not prefs:
                prof = self._profiles.get(business_id)
                email = prof.business_name if prof else "user@example.com"
                prefs = NotificationPreferences(business_id=business_id, email=email)
                self._preferences[business_id] = prefs
            return prefs

    def update_notification_preferences(
        self,
        business_id: str,
        prefs: NotificationPreferences,
    ) -> None:
        with self._lock:
            prefs.business_id = business_id
            self._preferences[business_id] = prefs

    def add_notification(self, business_id: str, notification: InAppNotification) -> None:
        with self._lock:
            notification.business_id = business_id
            notifs = self._notifications.setdefault(business_id, [])
            notifs.insert(0, notification)

    def list_notifications(
        self,
        business_id: str,
        unread_only: bool = False,
    ) -> list[InAppNotification]:
        with self._lock:
            notifs = list(self._notifications.get(business_id, []))
            if unread_only:
                notifs = [n for n in notifs if not n.read]
            return notifs

    def mark_notification_read(self, business_id: str, notification_id: str) -> bool:
        with self._lock:
            for n in self._notifications.get(business_id, []):
                if n.id == notification_id:
                    n.read = True
                    return True
            return False

    # 6. Beta Waitlist & Server-Side Membership
    def register_beta_waitlist(
        self,
        email: str,
        business_name: str | None = None,
        industry: str | None = None,
        notes: str | None = None,
    ) -> BetaWaitlistEntry:
        norm = _normalize_email(email)
        with self._lock:
            existing = self._beta_waitlist.get(norm)
            now_str = datetime.now(timezone.utc).isoformat()
            if existing:
                if business_name:
                    existing.business_name = business_name
                if industry:
                    existing.industry = industry
                if notes:
                    existing.notes = notes
                existing.updated_at = now_str
                return existing.model_copy(deep=True)
            is_approved = norm in self._beta_members or norm in _load_env_beta_allowlist()
            entry = BetaWaitlistEntry(
                email=email.strip(),
                normalized_email=norm,
                status=BetaStatus.APPROVED if is_approved else BetaStatus.PENDING,
                business_name=business_name,
                industry=industry,
                notes=notes,
                requested_at=now_str,
                updated_at=now_str,
            )
            self._beta_waitlist[norm] = entry
            return entry.model_copy(deep=True)

    def get_beta_waitlist_entry(self, email: str) -> BetaWaitlistEntry | None:
        norm = _normalize_email(email)
        with self._lock:
            entry = self._beta_waitlist.get(norm)
            return entry.model_copy(deep=True) if entry else None

    def list_beta_waitlist(self) -> list[BetaWaitlistEntry]:
        with self._lock:
            entries = [e.model_copy(deep=True) for e in self._beta_waitlist.values()]
            entries.sort(key=lambda e: e.requested_at, reverse=True)
            return entries

    def is_beta_approved(self, email: str) -> bool:
        norm = _normalize_email(email)
        if not norm:
            return False
        if norm in _load_env_beta_allowlist():
            return True
        with self._lock:
            member = self._beta_members.get(norm)
            return bool(member and member.status == BetaStatus.APPROVED)

    def approve_beta_member(
        self,
        email: str,
        source: str = "admin",
        uid: str | None = None,
        notes: str | None = None,
    ) -> BetaMember:
        norm = _normalize_email(email)
        now_str = datetime.now(timezone.utc).isoformat()
        with self._lock:
            member = BetaMember(
                email=email.strip(),
                normalized_email=norm,
                uid=uid,
                status=BetaStatus.APPROVED,
                source=source,
                notes=notes,
                approved_at=now_str,
            )
            self._beta_members[norm] = member
            if norm in self._beta_waitlist:
                self._beta_waitlist[norm].status = BetaStatus.APPROVED
                self._beta_waitlist[norm].updated_at = now_str
            return member.model_copy(deep=True)

    def revoke_beta_member(self, email: str) -> bool:
        norm = _normalize_email(email)
        with self._lock:
            member = self._beta_members.get(norm)
            if not member:
                return False
            member.status = BetaStatus.REVOKED
            if norm in self._beta_waitlist:
                self._beta_waitlist[norm].status = BetaStatus.REVOKED
                self._beta_waitlist[norm].updated_at = datetime.now(timezone.utc).isoformat()
            return True

    def list_beta_members(self) -> list[BetaMember]:
        with self._lock:
            members = [m.model_copy(deep=True) for m in self._beta_members.values()]
            members.sort(key=lambda m: m.approved_at, reverse=True)
            return members

    # 7. Cascading Deletion
    def delete_all_business_data(self, business_id: str) -> bool:
        with self._lock:
            self._profiles.pop(business_id, None)
            self._conversations.pop(business_id, None)
            self._captions.pop(business_id, None)
            self._news.pop(business_id, None)
            self._rejected_news_ids.pop(business_id, None)
            self._preferences.pop(business_id, None)
            self._notifications.pop(business_id, None)
            return True


class FirestoreRepository(BasePersistenceRepository):
    """Google Cloud Firestore repository with collection prefix isolation and local cache fallback."""

    def __init__(self, fallback: BasePersistenceRepository | None = None) -> None:
        self._fallback = fallback or LocalDocumentRepository()
        self._firestore_active = False
        self._prefix = os.environ.get("FIRESTORE_COLLECTION_PREFIX", "").strip()
        self._loaded_convs: set[str] = set()
        self._loaded_caps: set[str] = set()
        self._loaded_news: set[str] = set()

        try:
            import google.cloud.firestore

            project = os.environ.get("GOOGLE_CLOUD_PROJECT")
            if project and not os.environ.get("USE_LOCAL_STORAGE"):
                self._db = google.cloud.firestore.Client(project=project)
                self._firestore_active = True
            else:
                self._firestore_active = False
        except (ImportError, Exception) as exc:
            logger.info("Firestore client not initialized (%s); using local document repository.", exc)
            self._firestore_active = False

    @property
    def is_live_firestore(self) -> bool:
        return self._firestore_active

    @property
    def collection_prefix(self) -> str:
        return self._prefix

    def _biz_doc(self, business_id: str):
        return self._db.collection(f"{self._prefix}businesses").document(business_id)

    def _waitlist_col(self):
        return self._db.collection(f"{self._prefix}beta_waitlist")

    def _members_col(self):
        return self._db.collection(f"{self._prefix}beta_members")

    # 1. Profiles
    def get_profile(self, business_id: str) -> BusinessProfile | None:
        prof = self._fallback.get_profile(business_id)
        if not prof and self._firestore_active:
            try:
                doc = self._biz_doc(business_id).collection("data").document("profile").get()
                if doc.exists:
                    prof = BusinessProfile(**doc.to_dict())
                    self._fallback.save_profile(prof)
            except Exception as e:
                logger.warning("Firestore get_profile failed: %s", e)
        return prof

    def save_profile(self, profile: BusinessProfile) -> None:
        self._fallback.save_profile(profile)
        if self._firestore_active:
            try:
                self._biz_doc(profile.business_id).collection("data").document("profile").set(profile.model_dump())
            except Exception as e:
                logger.warning("Firestore save_profile failed: %s", e)

    def update_profile(self, business_id: str, updates: dict) -> BusinessProfile:
        # Ensure hydrated before update
        if not self._fallback.exists(business_id):
            self.get_profile(business_id)
        updated = self._fallback.update_profile(business_id, updates)
        if self._firestore_active:
            try:
                self._biz_doc(business_id).collection("data").document("profile").set(updated.model_dump())
            except Exception as e:
                logger.warning("Firestore update_profile failed: %s", e)
        return updated

    def exists(self, business_id: str) -> bool:
        if self._fallback.exists(business_id):
            return True
        if self._firestore_active:
            try:
                doc = self._biz_doc(business_id).collection("data").document("profile").get()
                return doc.exists
            except Exception:
                pass
        return False

    def delete_profile(self, business_id: str) -> bool:
        res = self._fallback.delete_profile(business_id)
        if self._firestore_active:
            try:
                self._biz_doc(business_id).collection("data").document("profile").delete()
            except Exception:
                pass
        return res

    # 2. Conversations
    def _hydrate_conversations(self, business_id: str) -> None:
        if not self._firestore_active or business_id in self._loaded_convs:
            return
        try:
            docs = self._biz_doc(business_id).collection("conversations").stream()
            for doc in docs:
                data = doc.to_dict() or {}
                if "year" not in data or "month" not in data:
                    continue
                conv = MonthlyConversation(**data)
                if not conv.messages:
                    msg_docs = doc.reference.collection("messages").stream()
                    msgs = [ChatMessage(**(m.to_dict() or {})) for m in msg_docs]
                    msgs.sort(key=lambda m: m.created_at)
                    conv.messages = msgs
                # Store hydrated conversation in local cache
                self._fallback._conversations.setdefault(business_id, {})[conv.id] = conv
            self._loaded_convs.add(business_id)
        except Exception as e:
            logger.warning("Firestore hydrate_conversations failed: %s", e)

    def _persist_conversation(self, business_id: str, conv: MonthlyConversation) -> None:
        if not self._firestore_active:
            return
        try:
            self._biz_doc(business_id).collection("conversations").document(conv.id).set(conv.model_dump())
        except Exception as e:
            logger.warning("Firestore persist_conversation failed: %s", e)

    def get_or_create_monthly_conversation(
        self, business_id: str, year: int, month: int, month_name: str
    ) -> tuple[MonthlyConversation, bool]:
        self._hydrate_conversations(business_id)
        conv, created = self._fallback.get_or_create_monthly_conversation(business_id, year, month, month_name)
        if created:
            self._persist_conversation(business_id, conv)
        return conv, created

    def get_monthly_conversation(
        self, business_id: str, year: int, month: int
    ) -> MonthlyConversation | None:
        self._hydrate_conversations(business_id)
        return self._fallback.get_monthly_conversation(business_id, year, month)

    def list_monthly_conversations(self, business_id: str) -> list[MonthlyConversation]:
        self._hydrate_conversations(business_id)
        return self._fallback.list_monthly_conversations(business_id)

    def append_message(
        self, business_id: str, year: int, month: int, message: ChatMessage
    ) -> None:
        self._hydrate_conversations(business_id)
        self._fallback.append_message(business_id, year, month, message)
        if self._firestore_active:
            try:
                conv = self._fallback.get_monthly_conversation(business_id, year, month)
                if conv:
                    self._persist_conversation(business_id, conv)
                conv_id = f"conv_{business_id}_{year}_{month:02d}"
                self._biz_doc(business_id).collection("conversations").document(conv_id).collection("messages").document(message.id).set(message.model_dump())
            except Exception as e:
                logger.warning("Firestore append_message failed: %s", e)

    def update_conversation_meta(
        self, business_id: str, year: int, month: int, **kwargs: Any
    ) -> MonthlyConversation:
        self._hydrate_conversations(business_id)
        conv = self._fallback.update_conversation_meta(business_id, year, month, **kwargs)
        self._persist_conversation(business_id, conv)
        return conv

    def get_last_active_month(self, business_id: str) -> tuple[int, int] | None:
        self._hydrate_conversations(business_id)
        return self._fallback.get_last_active_month(business_id)

    # 3. Captions
    def _hydrate_captions(self, business_id: str) -> None:
        if not self._firestore_active or business_id in self._loaded_caps:
            return
        try:
            docs = self._biz_doc(business_id).collection("captions").stream()
            for doc in docs:
                data = doc.to_dict()
                if data:
                    cap = CaptionDraft(**data)
                    self._fallback.save_caption(business_id, cap)
            self._loaded_caps.add(business_id)
        except Exception as e:
            logger.warning("Firestore hydrate_captions failed: %s", e)

    def _persist_caption(self, business_id: str, caption: CaptionDraft) -> None:
        if not self._firestore_active:
            return
        try:
            self._biz_doc(business_id).collection("captions").document(caption.id).set(caption.model_dump())
        except Exception as e:
            logger.warning("Firestore persist_caption failed: %s", e)

    def save_caption(self, business_id: str, caption: CaptionDraft) -> None:
        self._fallback.save_caption(business_id, caption)
        self._persist_caption(business_id, caption)

    def get_caption(self, business_id: str, caption_id: str) -> CaptionDraft | None:
        self._hydrate_captions(business_id)
        return self._fallback.get_caption(business_id, caption_id)

    def list_captions(
        self,
        business_id: str,
        month: str | None = None,
        year: int | None = None,
        board_only: bool = False,
        saved_only: bool = False,
    ) -> list[CaptionDraft]:
        self._hydrate_captions(business_id)
        return self._fallback.list_captions(
            business_id, month=month, year=year, board_only=board_only, saved_only=saved_only
        )

    def update_caption_revision(
        self, business_id: str, caption_id: str, new_text: str, new_hashtags: list[str] | None = None, note: str | None = None
    ) -> CaptionDraft:
        self._hydrate_captions(business_id)
        updated = self._fallback.update_caption_revision(business_id, caption_id, new_text, new_hashtags, note)
        self._persist_caption(business_id, updated)
        return updated

    def restore_caption_version(
        self, business_id: str, caption_id: str, target_version: int
    ) -> CaptionDraft:
        self._hydrate_captions(business_id)
        restored = self._fallback.restore_caption_version(business_id, caption_id, target_version)
        self._persist_caption(business_id, restored)
        return restored

    def update_caption_status(
        self, business_id: str, caption_id: str, status: CaptionStatus
    ) -> CaptionDraft:
        self._hydrate_captions(business_id)
        updated = self._fallback.update_caption_status(business_id, caption_id, status)
        self._persist_caption(business_id, updated)
        return updated

    def bulk_update_caption_status(
        self,
        business_id: str,
        status: CaptionStatus,
        caption_ids: list[str] | None = None,
        month: str | None = None,
        year: int | None = None,
    ) -> list[CaptionDraft]:
        self._hydrate_captions(business_id)
        updated = self._fallback.bulk_update_caption_status(business_id, status, caption_ids, month, year)
        for cap in updated:
            self._persist_caption(business_id, cap)
        return updated

    def save_caption_to_library(self, business_id: str, caption_id: str) -> CaptionDraft:
        self._hydrate_captions(business_id)
        updated = self._fallback.save_caption_to_library(business_id, caption_id)
        self._persist_caption(business_id, updated)
        return updated

    def add_caption_to_board(
        self, business_id: str, caption_id: str, week_number: int | None = None
    ) -> CaptionDraft:
        self._hydrate_captions(business_id)
        updated = self._fallback.add_caption_to_board(business_id, caption_id, week_number=week_number)
        self._persist_caption(business_id, updated)
        return updated

    def duplicate_caption(self, business_id: str, caption_id: str) -> CaptionDraft:
        self._hydrate_captions(business_id)
        created = self._fallback.duplicate_caption(business_id, caption_id)
        self._persist_caption(business_id, created)
        return created

    def delete_caption(self, business_id: str, caption_id: str) -> bool:
        self._hydrate_captions(business_id)
        existed = self._fallback.get_caption(business_id, caption_id)
        result = self._fallback.delete_caption(business_id, caption_id)
        if result and self._firestore_active:
            remaining = self._fallback.get_caption(business_id, caption_id)
            try:
                if remaining:
                    self._persist_caption(business_id, remaining)
                elif existed:
                    self._biz_doc(business_id).collection("captions").document(caption_id).delete()
            except Exception as e:
                logger.warning("Firestore delete_caption failed: %s", e)
        return result

    # 4. News Articles
    def _hydrate_news(self, business_id: str) -> None:
        if not self._firestore_active or business_id in self._loaded_news:
            return
        try:
            docs = self._biz_doc(business_id).collection("news").stream()
            for doc in docs:
                data = doc.to_dict()
                if data:
                    art = NewsArticle(**data)
                    self._fallback._news.setdefault(business_id, {})[art.id] = art
                    if art.approval_status == ArticleApprovalStatus.REJECTED:
                        self._fallback._rejected_news_ids.setdefault(business_id, set()).add(art.id)
            self._loaded_news.add(business_id)
        except Exception as e:
            logger.warning("Firestore hydrate_news failed: %s", e)

    def _persist_news_article(self, business_id: str, article: NewsArticle) -> None:
        if not self._firestore_active:
            return
        try:
            self._biz_doc(business_id).collection("news").document(article.id).set(article.model_dump())
        except Exception as e:
            logger.warning("Firestore persist_news_article failed: %s", e)

    def save_discovered_news(self, business_id: str, articles: list[NewsArticle]) -> None:
        self._hydrate_news(business_id)
        self._fallback.save_discovered_news(business_id, articles)
        for art in articles:
            saved = self._fallback.get_news_article(business_id, art.id)
            if saved:
                self._persist_news_article(business_id, saved)

    def list_news(
        self, business_id: str, status: ArticleApprovalStatus | None = None
    ) -> list[NewsArticle]:
        self._hydrate_news(business_id)
        return self._fallback.list_news(business_id, status)

    def get_news_article(self, business_id: str, article_id: str) -> NewsArticle | None:
        self._hydrate_news(business_id)
        return self._fallback.get_news_article(business_id, article_id)

    def approve_news_article(self, business_id: str, article_id: str) -> NewsArticle:
        self._hydrate_news(business_id)
        art = self._fallback.approve_news_article(business_id, article_id)
        self._persist_news_article(business_id, art)
        return art

    def set_article_platforms(
        self, business_id: str, article_id: str, platforms: list[str]
    ) -> NewsArticle:
        self._hydrate_news(business_id)
        art = self._fallback.set_article_platforms(business_id, article_id, platforms)
        self._persist_news_article(business_id, art)
        return art

    def reject_news_article(self, business_id: str, article_id: str) -> NewsArticle:
        self._hydrate_news(business_id)
        art = self._fallback.reject_news_article(business_id, article_id)
        self._persist_news_article(business_id, art)
        return art

    def set_news_article_status(
        self, business_id: str, article_id: str, status: ArticleApprovalStatus
    ) -> NewsArticle:
        self._hydrate_news(business_id)
        art = self._fallback.set_news_article_status(business_id, article_id, status)
        self._persist_news_article(business_id, art)
        return art

    def is_article_rejected(self, business_id: str, article_id: str) -> bool:
        self._hydrate_news(business_id)
        return self._fallback.is_article_rejected(business_id, article_id)

    def is_article_known(self, business_id: str, article_id: str) -> bool:
        self._hydrate_news(business_id)
        return self._fallback.is_article_known(business_id, article_id)

    # 5. Notifications
    def get_notification_preferences(self, business_id: str) -> NotificationPreferences:
        return self._fallback.get_notification_preferences(business_id)

    def update_notification_preferences(
        self, business_id: str, prefs: NotificationPreferences
    ) -> None:
        self._fallback.update_notification_preferences(business_id, prefs)
        if self._firestore_active:
            try:
                self._biz_doc(business_id).collection("data").document("notification_preferences").set(prefs.model_dump())
            except Exception as e:
                logger.warning("Firestore update_notification_preferences failed: %s", e)

    def add_notification(self, business_id: str, notification: InAppNotification) -> None:
        self._fallback.add_notification(business_id, notification)

    def list_notifications(
        self, business_id: str, unread_only: bool = False
    ) -> list[InAppNotification]:
        return self._fallback.list_notifications(business_id, unread_only)

    def mark_notification_read(self, business_id: str, notification_id: str) -> bool:
        return self._fallback.mark_notification_read(business_id, notification_id)

    # 6. Beta Waitlist & Server-Side Membership
    def register_beta_waitlist(
        self,
        email: str,
        business_name: str | None = None,
        industry: str | None = None,
        notes: str | None = None,
    ) -> BetaWaitlistEntry:
        entry = self._fallback.register_beta_waitlist(email, business_name=business_name, industry=industry, notes=notes)
        if self._firestore_active:
            try:
                self._waitlist_col().document(entry.normalized_email).set(entry.model_dump())
            except Exception as e:
                logger.warning("Firestore register_beta_waitlist failed: %s", e)
        return entry

    def get_beta_waitlist_entry(self, email: str) -> BetaWaitlistEntry | None:
        entry = self._fallback.get_beta_waitlist_entry(email)
        if not entry and self._firestore_active:
            try:
                norm = _normalize_email(email)
                doc = self._waitlist_col().document(norm).get()
                if doc.exists:
                    entry = BetaWaitlistEntry(**doc.to_dict())
                    self._fallback._beta_waitlist[norm] = entry
            except Exception as e:
                logger.warning("Firestore get_beta_waitlist_entry failed: %s", e)
        return entry

    def list_beta_waitlist(self) -> list[BetaWaitlistEntry]:
        if self._firestore_active:
            try:
                for doc in self._waitlist_col().stream():
                    data = doc.to_dict()
                    if data:
                        entry = BetaWaitlistEntry(**data)
                        self._fallback._beta_waitlist[entry.normalized_email] = entry
            except Exception as e:
                logger.warning("Firestore list_beta_waitlist failed: %s", e)
        return self._fallback.list_beta_waitlist()

    def is_beta_approved(self, email: str) -> bool:
        if self._fallback.is_beta_approved(email):
            return True
        if self._firestore_active and email:
            try:
                norm = _normalize_email(email)
                doc = self._members_col().document(norm).get()
                if doc.exists:
                    member = BetaMember(**doc.to_dict())
                    self._fallback._beta_members[norm] = member
                    return member.status == BetaStatus.APPROVED
            except Exception as e:
                logger.warning("Firestore is_beta_approved failed: %s", e)
        return False

    def approve_beta_member(
        self,
        email: str,
        source: str = "admin",
        uid: str | None = None,
        notes: str | None = None,
    ) -> BetaMember:
        member = self._fallback.approve_beta_member(email, source=source, uid=uid, notes=notes)
        if self._firestore_active:
            try:
                self._members_col().document(member.normalized_email).set(member.model_dump())
                wl = self._fallback.get_beta_waitlist_entry(email)
                if wl:
                    self._waitlist_col().document(wl.normalized_email).set(wl.model_dump())
            except Exception as e:
                logger.warning("Firestore approve_beta_member failed: %s", e)
        return member

    def revoke_beta_member(self, email: str) -> bool:
        ok = self._fallback.revoke_beta_member(email)
        if self._firestore_active:
            try:
                norm = _normalize_email(email)
                self._members_col().document(norm).set({"status": BetaStatus.REVOKED.value}, merge=True)
                ok = True
            except Exception as e:
                logger.warning("Firestore revoke_beta_member failed: %s", e)
        return ok

    def list_beta_members(self) -> list[BetaMember]:
        if self._firestore_active:
            try:
                for doc in self._members_col().stream():
                    data = doc.to_dict()
                    if data:
                        member = BetaMember(**data)
                        self._fallback._beta_members[member.normalized_email] = member
            except Exception as e:
                logger.warning("Firestore list_beta_members failed: %s", e)
        return self._fallback.list_beta_members()

    # 7. Cascading Deletion
    def delete_all_business_data(self, business_id: str) -> bool:
        self._loaded_convs.discard(business_id)
        self._loaded_caps.discard(business_id)
        self._loaded_news.discard(business_id)
        res = self._fallback.delete_all_business_data(business_id)
        if self._firestore_active:
            try:
                biz_ref = self._biz_doc(business_id)
                for col_name in ("data", "captions", "news", "conversations"):
                    for doc in biz_ref.collection(col_name).stream():
                        if col_name == "conversations":
                            for msg in doc.reference.collection("messages").stream():
                                msg.reference.delete()
                        doc.reference.delete()
                biz_ref.delete()
            except Exception as e:
                logger.warning("Firestore delete_all_business_data failed: %s", e)
        return res


_REPOSITORY: BasePersistenceRepository | None = None


def get_persistence_repository() -> BasePersistenceRepository:
    """Return default configured persistence repository."""
    global _REPOSITORY
    if _REPOSITORY is None:
        _REPOSITORY = FirestoreRepository()
    return _REPOSITORY


def set_persistence_repository(repo: BasePersistenceRepository) -> None:
    """Override persistence repository for unit testing."""
    global _REPOSITORY
    _REPOSITORY = repo
