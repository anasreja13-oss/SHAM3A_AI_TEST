"""Morocco time.

Decree 2.26.530 returned Morocco to GMT permanently on 2026-09-20 (no Ramadan
change). The offset is a setting so a future decree needs no code change, and it
does not depend on the runner's (possibly outdated) time zone database.
"""
from datetime import datetime, timedelta, timezone


def local_tz(settings):
    return timezone(timedelta(hours=settings["schedule"]["utc_offset_hours"]))


def local_now(settings, now_utc=None):
    return (now_utc or datetime.now(timezone.utc)).astimezone(local_tz(settings))


def publish_moment(settings, now_utc=None):
    hour, minute = map(int, settings["schedule"]["publish_time"].split(":"))
    return local_now(settings, now_utc).replace(hour=hour, minute=minute, second=0, microsecond=0)


def seconds_to_wait(settings, now_utc=None):
    """Seconds until today's publish time; 0 if passed or too far away (manual run)."""
    now = local_now(settings, now_utc)
    delta = (publish_moment(settings, now_utc) - now).total_seconds()
    return delta if 0 < delta <= settings["schedule"]["max_wait_minutes"] * 60 else 0
