"""Industry and tone/voice models for SoCo Agent."""

from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class IndustryType(str, Enum):
    """The nine supported industries in SoCo."""
    CONSTRUCTION_CIVIL_ENGINEERING = "construction_civil_engineering"
    NONPROFIT = "nonprofit"
    RESTAURANT = "restaurant"
    LAW_OFFICE = "law_office"
    REAL_ESTATE = "real_estate"
    ECOMMERCE_RETAIL = "ecommerce_retail"
    BEAUTY_SALON = "beauty_salon"
    FITNESS_HEALTHCARE = "fitness_healthcare"
    EDUCATION = "education"

    @classmethod
    def from_str(cls, value: str) -> IndustryType:
        """Resolve industry enum from string or alias."""
        clean = value.strip().lower().replace(" ", "_").replace("/", "_").replace("&", "_").replace("-", "_")
        for member in cls:
            if clean == member.value:
                return member
        # Explicit alias mappings
        aliases = {
            "restaurant_cafe": cls.RESTAURANT,
            "restaurant_and_cafe": cls.RESTAURANT,
            "cafe": cls.RESTAURANT,
            "law_office_legal_services": cls.LAW_OFFICE,
            "law_professional_services": cls.LAW_OFFICE,
            "legal_services": cls.LAW_OFFICE,
            "legal": cls.LAW_OFFICE,
            "law": cls.LAW_OFFICE,
            "real_estate": cls.REAL_ESTATE,
            "realtor": cls.REAL_ESTATE,
            "property": cls.REAL_ESTATE,
            "broker": cls.REAL_ESTATE,
            "ecommerce_retail": cls.ECOMMERCE_RETAIL,
            "ecommerce": cls.ECOMMERCE_RETAIL,
            "retail": cls.ECOMMERCE_RETAIL,
            "retail_shopping": cls.ECOMMERCE_RETAIL,
            "beauty_salon": cls.BEAUTY_SALON,
            "beauty": cls.BEAUTY_SALON,
            "salon": cls.BEAUTY_SALON,
            "spa": cls.BEAUTY_SALON,
            "fitness_healthcare": cls.FITNESS_HEALTHCARE,
            "fitness": cls.FITNESS_HEALTHCARE,
            "healthcare": cls.FITNESS_HEALTHCARE,
            "wellness": cls.FITNESS_HEALTHCARE,
            "clinic": cls.FITNESS_HEALTHCARE,
            "gym": cls.FITNESS_HEALTHCARE,
            "education": cls.EDUCATION,
            "school": cls.EDUCATION,
            "academy": cls.EDUCATION,
            "university": cls.EDUCATION,
            "college": cls.EDUCATION,
            "construction_roofing": cls.CONSTRUCTION_CIVIL_ENGINEERING,
            "roofing": cls.CONSTRUCTION_CIVIL_ENGINEERING,
            "construction": cls.CONSTRUCTION_CIVIL_ENGINEERING,
            "civil_engineering": cls.CONSTRUCTION_CIVIL_ENGINEERING,
            "nonprofit_impact": cls.NONPROFIT,
            "philanthropy": cls.NONPROFIT,
            "charity": cls.NONPROFIT,
        }
        if clean in aliases:
            return aliases[clean]

        for member in cls:
            if clean in member.value or member.value in clean:
                return member

        # Fallbacks by keyword
        if "construction" in clean or "civil" in clean or "engineer" in clean or "roof" in clean:
            return cls.CONSTRUCTION_CIVIL_ENGINEERING
        if "nonprofit" in clean or "charity" in clean or "npo" in clean or "impact" in clean:
            return cls.NONPROFIT
        if "restaurant" in clean or "food" in clean or "cafe" in clean or "dining" in clean:
            return cls.RESTAURANT
        if "law" in clean or "legal" in clean or "attorney" in clean:
            return cls.LAW_OFFICE
        if "real_estate" in clean or "estate" in clean or "property" in clean or "realt" in clean:
            return cls.REAL_ESTATE
        if "commerce" in clean or "retail" in clean or "shop" in clean or "store" in clean:
            return cls.ECOMMERCE_RETAIL
        if "salon" in clean or "beauty" in clean or "hair" in clean or "spa" in clean or "esthetic" in clean:
            return cls.BEAUTY_SALON
        if "fitness" in clean or "health" in clean or "medical" in clean or "wellness" in clean or "gym" in clean:
            return cls.FITNESS_HEALTHCARE
        if "educat" in clean or "school" in clean or "learn" in clean or "teach" in clean or "academ" in clean:
            return cls.EDUCATION

        raise ValueError(f"Unknown industry: '{value}'. Must be one of: {[m.value for m in cls]}")


class IndustryObservance(BaseModel):
    """An industry-specific holiday or awareness observance."""
    name: str
    month: int = Field(ge=1, le=12)
    day: int | None = Field(default=None, ge=1, le=31)
    description: str
    floating_rule: str | None = None
    is_month_long: bool = False
    priority: int = 1  # 1 = top-relevance default, 2 = secondary
    keywords: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class IndustryProfile(BaseModel):
    """Deterministic tone, voice, and industry configuration profile."""
    id: IndustryType
    display_name: str
    tone: str
    voice: str
    focus_areas: list[str]
    recommended_hashtags: list[str]
    observances: list[IndustryObservance] = Field(default_factory=list)
    writing_guidelines: list[str] = Field(default_factory=list)
