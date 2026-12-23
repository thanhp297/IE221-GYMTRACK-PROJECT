"""Ngày giờ theo giờ Việt Nam, dùng chung cho mọi service."""

from datetime import date, datetime, timedelta, timezone

GIO_VIET_NAM = timezone(timedelta(hours=7))


def bay_gio() -> datetime:
    return datetime.now(GIO_VIET_NAM)


def hom_nay() -> date:
    return bay_gio().date()
