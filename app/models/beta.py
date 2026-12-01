"""Beta waitlist and server-side membership models."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class BetaStatus(StrEnum):
    """Status of a beta waitlist request or membership."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    REVOKED = "revoked"


class BetaWaitlistEntry(BaseModel):
    """Persistent beta access registration stored server-side."""
    email: str
    normalized_email: str
    status: BetaStatus = BetaStatus.PENDING
    business_name: str | None = None
    industry: str | None = None
    notes: str | None = None
    requested_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


class BetaMember(BaseModel):
    """Server-authoritative approved beta member record."""
    email: str
    normalized_email: str
    uid: str | None = None
    status: BetaStatus = BetaStatus.APPROVED
    source: str = Field(default="admin", description="allowlist, invitation, admin, or existing_account")
    notes: str | None = None
    approved_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
