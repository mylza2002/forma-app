from datetime import date, datetime

from django.utils import timezone


def business_now(instant: datetime | None = None) -> datetime:
    """Convert an aware instant to the configured business zone."""
    return timezone.localtime(instant, timezone.get_default_timezone())


def business_date(instant: datetime | None = None) -> date:
    """Return the calendar date in the business zone."""
    return business_now(instant).date()
