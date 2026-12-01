"""Calendar and holiday services for conversational monthly planning.

Handles:
- Automatic local month/year detection
- Conversational opening prompt ("What do you have going on for [current month]?")
- Deterministic federal holidays, social media holidays, and industry observances
- Weekly calendar date calculations and suggested posting dates
"""

from __future__ import annotations

import calendar
from datetime import date, datetime
from typing import Any
from pydantic import BaseModel

from app.config.industries import get_industry_profile
from app.models.industry import IndustryType


class ObservanceItem(BaseModel):
    """Normalized holiday or observance entry."""
    name: str
    category: str  # "federal_holiday", "social_holiday", "industry_observance"
    month: int
    day: int
    date_str: str
    description: str


# Static and rule-based holidays
FEDERAL_HOLIDAYS_FIXED = {
    (1, 1): ("New Year's Day", "Federal holiday celebrating the start of the year"),
    (6, 19): ("Juneteenth National Independence Day", "Federal holiday commemorating the end of slavery"),
    (7, 4): ("Independence Day", "Federal holiday commemorating the Declaration of Independence"),
    (11, 11): ("Veterans Day", "Federal holiday honoring military veterans"),
    (12, 25): ("Christmas Day", "Federal holiday celebrating Christmas"),
}

SOCIAL_MEDIA_HOLIDAYS_FIXED = {
    (2, 14): ("Valentine's Day", "Social holiday of appreciation and affection"),
    (3, 8): ("International Women's Day", "Global celebration of social and economic achievements"),
    (4, 11): ("National Pet Day", "Engaging social holiday celebrating beloved companions"),
    (4, 22): ("Earth Day", "Environmental sustainability and community stewardship"),
    (7, 17): ("World Emoji Day", "Fun social media engagement day"),
    (8, 17): ("National Nonprofit Day", "Recognizing impact of charitable organizations"),
    (10, 10): ("World Mental Health Day", "Awareness and community support observance"),
    (10, 31): ("Halloween", "Festive cultural celebration"),
    (12, 31): ("New Year's Eve", "Reflections and looking forward to the new year"),
}


def get_current_month_info(ref_date: datetime | date | None = None) -> tuple[int, int, str]:
    """Return (year, month_number, month_name) for local date."""
    if ref_date is None:
        ref_date = datetime.now()
    year = ref_date.year
    month = ref_date.month
    month_name = calendar.month_name[month]
    return year, month, month_name


def format_conversational_opening(month_name: str | None = None) -> str:
    """Format natural returning user greeting.

    Example: 'What do you have going on for November?'
    """
    if month_name is None:
        _, _, month_name = get_current_month_info()
    return f"What do you have going on for {month_name}?"


WEEKDAY_NAME_TO_INT: dict[str, int] = {
    "mon": calendar.MONDAY,
    "tue": calendar.TUESDAY,
    "wed": calendar.WEDNESDAY,
    "thu": calendar.THURSDAY,
    "fri": calendar.FRIDAY,
    "sat": calendar.SATURDAY,
    "sun": calendar.SUNDAY,
}

MONTH_NAME_TO_INT: dict[str, int] = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def get_nth_weekday_of_month(year: int, month: int, weekday: int, n: int) -> int:
    """Find day of month for the nth weekday (0=Mon, ..., 6=Sun)."""
    cal = calendar.monthcalendar(year, month)
    match_count = 0
    for week in cal:
        day = week[weekday]
        if day != 0:
            match_count += 1
            if match_count == n:
                return day
    raise ValueError(f"Cannot find {n}-th weekday {weekday} in {year}-{month}")


def get_last_weekday_of_month(year: int, month: int, weekday: int) -> int:
    """Find day of month for the last weekday (e.g. Memorial Day)."""
    cal = calendar.monthcalendar(year, month)
    for week in reversed(cal):
        day = week[weekday]
        if day != 0:
            return day
    raise ValueError(f"Cannot find last weekday {weekday} in {year}-{month}")


def evaluate_floating_rule(rule: str, year: int, month: int) -> int | None:
    """Deterministically calculate day of month for any year using floating rule string.

    Supports:
    - Nth weekday: e.g. "1st_mon_oct", "2nd_mon_jan", "3rd_tue_nov", "1st_wed_may", "3rd_thu_nov", "1st_fri_feb"
    - Last weekday: e.g. "last_mon_may"
    - Thanksgiving-relative: "thanksgiving_+1" (Black Friday), "thanksgiving_+2" (Small Business Sat),
      "thanksgiving_+4" (Cyber Monday), "thanksgiving_+5" (Giving Tuesday)
    - Week anchors: "1st_full_week_may", "3rd_week_oct", "3rd_week_feb"
    """
    clean_rule = rule.strip().lower()

    # Thanksgiving-relative rules
    if clean_rule in ("thanksgiving", "thanksgiving_day"):
        if month == 11:
            return get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
        return None

    if clean_rule in ("black_friday", "thanksgiving_+1"):
        if month == 11:
            tg = get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
            return tg + 1
        return None

    if clean_rule in ("small_business_saturday", "thanksgiving_+2"):
        if month == 11:
            tg = get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
            return tg + 2
        return None

    if clean_rule in ("cyber_monday", "thanksgiving_+4"):
        tg = get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
        target_day = tg + 4
        if month == 11 and target_day <= 30:
            return target_day
        if month == 12 and target_day > 30:
            return target_day - 30
        return None

    if clean_rule in ("giving_tuesday", "thanksgiving_+5", "tue_post_thanksgiving"):
        tg = get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
        target_day = tg + 5
        if month == 11:
            return min(target_day, 30)
        if month == 12 and target_day > 30:
            return target_day - 30
        return None

    # Week-based anchor patterns
    if clean_rule in ("1st_full_week_may", "teacher_appreciation_week"):
        if month == 5:
            return get_nth_weekday_of_month(year, 5, calendar.TUESDAY, 1)
        return None

    if clean_rule in ("3rd_week_oct", "pro_bono_week"):
        if month == 10:
            return get_nth_weekday_of_month(year, 10, calendar.TUESDAY, 3)
        return None

    if clean_rule in ("3rd_week_feb", "engineers_week"):
        if month == 2:
            return get_nth_weekday_of_month(year, 2, calendar.SUNDAY, 3)
        return None

    # Nth weekday of month: e.g. "1st_mon_oct", "2nd_mon_jan", "3rd_sat_sep"
    import re
    nth_match = re.match(r"^(\d)(?:st|nd|rd|th)?_([a-z]{3})_([a-z]{3})$", clean_rule)
    if nth_match:
        n_val = int(nth_match.group(1))
        wday_str = nth_match.group(2)
        m_str = nth_match.group(3)
        target_m = MONTH_NAME_TO_INT.get(m_str)
        wday_int = WEEKDAY_NAME_TO_INT.get(wday_str)
        if target_m == month and wday_int is not None:
            return get_nth_weekday_of_month(year, month, wday_int, n_val)
        return None

    # Last weekday of month: e.g. "last_mon_may"
    last_match = re.match(r"^last_([a-z]{3})_([a-z]{3})$", clean_rule)
    if last_match:
        wday_str = last_match.group(1)
        m_str = last_match.group(2)
        target_m = MONTH_NAME_TO_INT.get(m_str)
        wday_int = WEEKDAY_NAME_TO_INT.get(wday_str)
        if target_m == month and wday_int is not None:
            return get_last_weekday_of_month(year, month, wday_int)
        return None

    return None


def get_floating_federal_holidays(year: int, month: int) -> list[tuple[int, str, str]]:
    """Return floating holidays (day, name, description) for month."""
    results = []
    if month == 1:
        # MLK Day: 3rd Monday
        day = get_nth_weekday_of_month(year, 1, calendar.MONDAY, 3)
        results.append((day, "Martin Luther King Jr. Day", "Federal holiday honoring Dr. King"))
    elif month == 2:
        # Presidents' Day: 3rd Monday
        day = get_nth_weekday_of_month(year, 2, calendar.MONDAY, 3)
        results.append((day, "Presidents' Day", "Federal holiday celebrating Washington and Lincoln"))
    elif month == 5:
        # Memorial Day: Last Monday
        day = get_last_weekday_of_month(year, 5, calendar.MONDAY)
        results.append((day, "Memorial Day", "Federal holiday honoring fallen service members"))
    elif month == 9:
        # Labor Day: 1st Monday
        day = get_nth_weekday_of_month(year, 9, calendar.MONDAY, 1)
        results.append((day, "Labor Day", "Federal holiday recognizing workers and labor movement"))
    elif month == 10:
        # Columbus / Indigenous Peoples Day: 2nd Monday
        day = get_nth_weekday_of_month(year, 10, calendar.MONDAY, 2)
        results.append((day, "Indigenous Peoples' Day / Columbus Day", "Federal holiday commemorating culture and history"))
    elif month == 11:
        # Thanksgiving: 4th Thursday
        day = get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
        results.append((day, "Thanksgiving Day", "Federal holiday of gratitude and gathering"))
        # Small Business Saturday (Saturday after Thanksgiving)
        results.append((day + 2, "Small Business Saturday", "Celebrating local shops and independent businesses"))
        # Giving Tuesday (Tuesday after Thanksgiving = Thanksgiving + 5 days)
        # Included in November for monthly planning; also in December when spilling over
        tues_day = day + 5
        num_days_nov = calendar.monthrange(year, 11)[1]
        if tues_day <= num_days_nov:
            results.append((tues_day, "Giving Tuesday", "Global day of generosity and nonprofit giving"))
        else:
            results.append((num_days_nov, "Giving Tuesday", "Global day of generosity and nonprofit giving"))
    elif month == 12:
        # Giving Tuesday falls in December when Thanksgiving is on Nov 26 or later
        thanksgiving_day = get_nth_weekday_of_month(year, 11, calendar.THURSDAY, 4)
        tues_day = thanksgiving_day + 5
        num_days_nov = calendar.monthrange(year, 11)[1]
        if tues_day > num_days_nov:
            dec_day = tues_day - num_days_nov
            results.append((dec_day, "Giving Tuesday", "Global day of generosity and nonprofit giving"))
    return results


def _normalize_title(title: str) -> str:
    """Normalize title for exact deduplication."""
    import re
    return re.sub(r"[^a-z0-9]", "", title.lower())


def get_month_observances(
    year: int,
    month: int,
    industry: IndustryType | str | None = None,
) -> list[ObservanceItem]:
    """Retrieve all deterministic federal, social, and industry observances for month and year.
    
    Guarantees:
    - Floating holidays are accurately calculated dynamically for any year (2025-2030+).
    - Fixed holidays carry forward automatically without annual manual data uploads.
    - Observances are deduplicated by title and date.
    """
    items: list[ObservanceItem] = []
    seen_keys: set[tuple[int, str]] = set()

    def add_item(name: str, category: str, day: int, desc: str, priority: int = 2) -> None:
        norm = _normalize_title(name)
        key = (day, norm)
        if key in seen_keys or any(k[1] == norm for k in seen_keys):
            return
        seen_keys.add(key)
        items.append(ObservanceItem(
            name=name,
            category=category,
            month=month,
            day=day,
            date_str=f"{year}-{month:02d}-{day:02d}",
            description=desc,
        ))

    # 1. Fixed Federal Holidays (carry forward automatically)
    for (m, d), (name, desc) in FEDERAL_HOLIDAYS_FIXED.items():
        if m == month:
            add_item(name, "federal_holiday", d, desc, priority=1)

    # 2. Floating Federal & Key Social Holidays (dynamically calculated for target year)
    for d, name, desc in get_floating_federal_holidays(year, month):
        cat = "social_holiday" if "Small Business" in name or "Giving Tuesday" in name else "federal_holiday"
        add_item(name, cat, d, desc, priority=1)

    # 3. Fixed Social Media Holidays (carry forward automatically)
    for (m, d), (name, desc) in SOCIAL_MEDIA_HOLIDAYS_FIXED.items():
        if m == month:
            add_item(name, "social_holiday", d, desc, priority=2)

    # 4. Industry-Specific Observances (evaluated with recurrence engine)
    if industry:
        profile = get_industry_profile(industry)
        max_days = calendar.monthrange(year, month)[1]

        for obs in profile.observances:
            day: int | None = None

            if obs.floating_rule:
                day = evaluate_floating_rule(obs.floating_rule, year, month)
            elif obs.month == month:
                if obs.day is not None:
                    # Leap year safety check
                    if month == 2 and obs.day == 29 and not calendar.isleap(year):
                        day = 28
                    else:
                        day = min(obs.day, max_days)
                elif obs.is_month_long:
                    day = 15  # Default mid-month anchor for month-long observances
                else:
                    day = 15

            if day is not None and 1 <= day <= max_days:
                add_item(
                    name=obs.name,
                    category="industry_observance",
                    day=day,
                    desc=obs.description,
                    priority=getattr(obs, "priority", 1),
                )

    # Sort deterministically by day
    items.sort(key=lambda x: x.day)
    return items


def get_curated_month_observances(
    year: int,
    month: int,
    industry: IndustryType | str | None = None,
    limit: int = 3,
) -> list[ObservanceItem]:
    """Select the top 2-3 most relevant, high-impact observances for monthly content planning.

    Guarantees:
    - Prioritizes domain-specific industry observances first (highest sector relevance).
    - Balances with major federal/cultural moments.
    - Prevents holiday clutter so user business activities remain the primary spotlight.
    """
    all_items = get_month_observances(year, month, industry)
    if not all_items or len(all_items) <= limit:
        return all_items

    # Tier 1: Industry-specific observances
    industry_items = [it for it in all_items if it.category == "industry_observance"]
    # Tier 2: Major federal holidays
    major_federal = [it for it in all_items if it.category == "federal_holiday"]
    # Tier 3: Social holidays
    social_items = [it for it in all_items if it.category == "social_holiday"]

    curated: list[ObservanceItem] = []
    seen_weeks: set[int] = set()

    # Step A: Pick top industry observances (up to limit - 1 if major federal exists)
    for it in industry_items:
        w = assign_day_to_week(it.day)
        if w not in seen_weeks:
            curated.append(it)
            seen_weeks.add(w)
            if len(curated) >= limit - (1 if major_federal else 0):
                break

    # Step B: Pick 1 major federal holiday if available
    for it in major_federal:
        if it not in curated:
            curated.append(it)
            break

    # Step C: Fill remainder if needed
    for it in (industry_items + social_items):
        if len(curated) >= limit:
            break
        if it not in curated:
            curated.append(it)

    curated.sort(key=lambda x: x.day)
    return curated


def assign_day_to_week(day: int) -> int:
    """Map day of month into standard calendar week bucket (1-5)."""
    if day <= 7:
        return 1
    elif day <= 14:
        return 2
    elif day <= 21:
        return 3
    elif day <= 28:
        return 4
    return 5


def get_suggested_dates_for_week(year: int, month: int, week_number: int) -> list[str]:
    """Calculate 2-3 optimal posting dates for given week (e.g. Tue, Thu)."""
    num_days = calendar.monthrange(year, month)[1]
    start_day = (week_number - 1) * 7 + 1
    end_day = min(week_number * 7, num_days)

    suggested = []
    for d in range(start_day, end_day + 1):
        # Prefer Tuesday (1) and Thursday (3) or Friday (4)
        weekday = calendar.weekday(year, month, d)
        if weekday in (calendar.TUESDAY, calendar.THURSDAY):
            suggested.append(f"{year}-{month:02d}-{d:02d}")

    # Fallback if none matched
    if not suggested:
        mid_day = min(start_day + 2, num_days)
        suggested.append(f"{year}-{month:02d}-{mid_day:02d}")

    return suggested
