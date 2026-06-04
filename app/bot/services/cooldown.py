from __future__ import annotations

from datetime import UTC, datetime


class CooldownService:
    def is_allowed(self, latest_triggered_at: datetime | None, cooldown_seconds: int) -> bool:
        if latest_triggered_at is None or cooldown_seconds <= 0:
            return True
        latest = latest_triggered_at
        if latest.tzinfo is None:
            latest = latest.replace(tzinfo=UTC)
        return (datetime.now(UTC) - latest).total_seconds() >= cooldown_seconds
