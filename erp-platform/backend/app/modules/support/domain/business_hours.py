from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

BusinessWindow = tuple[int, time, time]


def add_business_minutes(
    start: datetime,
    minutes: int,
    windows: list[BusinessWindow],
    timezone: str,
) -> datetime | None:
    if minutes <= 0:
        return start
    if not windows:
        return None

    zone = ZoneInfo(timezone)
    cursor = start.astimezone(zone)
    remaining = minutes
    schedule: dict[int, list[tuple[time, time]]] = {}
    for weekday, opens_at, closes_at in windows:
        if opens_at < closes_at:
            schedule.setdefault(weekday, []).append((opens_at, closes_at))

    day = cursor.date()
    for _ in range(3660):
        for opens_at, closes_at in sorted(schedule.get(day.weekday(), [])):
            opening = datetime.combine(day, opens_at, tzinfo=zone)
            closing = datetime.combine(day, closes_at, tzinfo=zone)
            current = max(cursor, opening)
            if current >= closing:
                continue
            available = int((closing - current).total_seconds() // 60)
            if remaining <= available:
                return (current + timedelta(minutes=remaining)).astimezone(UTC)
            remaining -= available
        day += timedelta(days=1)
        cursor = datetime.combine(day, time.min, tzinfo=zone)
    return None


def business_minutes_between(
    start: datetime,
    end: datetime,
    windows: list[BusinessWindow],
    timezone: str,
) -> int:
    if end <= start or not windows:
        return 0

    zone = ZoneInfo(timezone)
    local_start = start.astimezone(zone)
    local_end = end.astimezone(zone)
    schedule: dict[int, list[tuple[time, time]]] = {}
    for weekday, opens_at, closes_at in windows:
        if opens_at < closes_at:
            schedule.setdefault(weekday, []).append((opens_at, closes_at))

    total_seconds = 0
    day: date = local_start.date()
    while day <= local_end.date():
        for opens_at, closes_at in schedule.get(day.weekday(), []):
            opening = datetime.combine(day, opens_at, tzinfo=zone)
            closing = datetime.combine(day, closes_at, tzinfo=zone)
            overlap_start = max(local_start, opening)
            overlap_end = min(local_end, closing)
            if overlap_end > overlap_start:
                total_seconds += (overlap_end - overlap_start).total_seconds()
        day += timedelta(days=1)
    return int(total_seconds // 60)


def active_business_minutes(
    start: datetime,
    end: datetime,
    status_events: list[tuple[datetime, str, str]],
    windows: list[BusinessWindow],
    timezone: str,
) -> int:
    if end <= start or not windows:
        return 0

    waiting_statuses = {"WAITING_FOR_CUSTOMER", "WAITING_FOR_PARTS"}
    closed_statuses = {"RESOLVED", "CLOSED"}
    cursor = start
    paused = False
    resolved = False
    total = 0
    for changed_at, previous, current in sorted(status_events, key=lambda event: event[0]):
        if changed_at <= cursor or changed_at > end:
            continue
        if not paused and not resolved:
            total += business_minutes_between(cursor, changed_at, windows, timezone)
        if current in waiting_statuses:
            paused = True
        elif previous in waiting_statuses:
            paused = False
        if current in closed_statuses:
            resolved = True
        elif previous in closed_statuses and current == "IN_PROGRESS":
            resolved = False
            paused = False
        cursor = changed_at

    if not paused and not resolved:
        total += business_minutes_between(cursor, end, windows, timezone)
    return total
