from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import BusinessConnection, Owner, PendingReply, Rule, TriggerLog
from app.bot.i18n import normalize_language_code


class OwnerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert(
        self,
        telegram_user_id: int,
        first_name: str | None,
        username: str | None,
        language_code: str | None = None,
    ) -> Owner:
        owner = await self.get(telegram_user_id)
        if owner is None:
            owner = Owner(
                telegram_user_id=telegram_user_id,
                first_name=first_name,
                username=username,
                language_code=normalize_language_code(language_code),
            )
            self.session.add(owner)
        else:
            owner.first_name = first_name
            owner.username = username
        await self.session.flush()
        return owner

    async def get(self, telegram_user_id: int) -> Owner | None:
        return await self.session.get(Owner, telegram_user_id)

    async def set_paused(self, telegram_user_id: int, is_paused: bool) -> None:
        owner = await self.get(telegram_user_id)
        if owner is None:
            owner = Owner(telegram_user_id=telegram_user_id, is_paused=is_paused)
            self.session.add(owner)
        else:
            owner.is_paused = is_paused
        await self.session.flush()

    async def set_language(self, telegram_user_id: int, language_code: str) -> Owner:
        owner = await self.get(telegram_user_id)
        if owner is None:
            owner = Owner(
                telegram_user_id=telegram_user_id,
                language_code=normalize_language_code(language_code),
            )
            self.session.add(owner)
        else:
            owner.language_code = normalize_language_code(language_code)
        await self.session.flush()
        return owner


class BusinessConnectionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert(
        self,
        *,
        business_connection_id: str,
        owner_user_id: int,
        user_chat_id: int | None,
        is_enabled: bool,
        can_reply: bool | None,
        rights: dict[str, Any] | None,
        connected_at: datetime | None,
    ) -> BusinessConnection:
        connection = await self.get(business_connection_id)
        if connection is None:
            connection = BusinessConnection(
                business_connection_id=business_connection_id,
                owner_user_id=owner_user_id,
            )
            self.session.add(connection)
        connection.user_chat_id = user_chat_id
        connection.is_enabled = is_enabled
        connection.can_reply = can_reply
        connection.rights = rights
        connection.connected_at = connected_at
        await self.session.flush()
        return connection

    async def get(self, business_connection_id: str) -> BusinessConnection | None:
        return await self.session.get(BusinessConnection, business_connection_id)


class RuleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        owner_user_id: int,
        name: str,
        keywords: list[str],
        replies: list[str],
        mode: str = "suggest",
        priority: int = 100,
        cooldown_seconds: int = 1800,
    ) -> Rule:
        rule = Rule(
            owner_user_id=owner_user_id,
            name=name,
            keywords=keywords,
            replies=replies,
            mode=mode,
            is_active=True,
            priority=priority,
            cooldown_seconds=cooldown_seconds,
        )
        self.session.add(rule)
        await self.session.flush()
        return rule

    async def list_for_owner(self, owner_user_id: int, *, active_only: bool = False) -> list[Rule]:
        stmt = (
            select(Rule)
            .where(Rule.owner_user_id == owner_user_id)
            .order_by(desc(Rule.priority), desc(Rule.updated_at), Rule.id.asc())
        )
        if active_only:
            stmt = stmt.where(Rule.is_active.is_(True))
        return list((await self.session.scalars(stmt)).all())

    async def get_for_owner(self, owner_user_id: int, rule_id: int) -> Rule | None:
        stmt = select(Rule).where(Rule.owner_user_id == owner_user_id, Rule.id == rule_id)
        return await self.session.scalar(stmt)

    async def set_active(self, owner_user_id: int, rule_id: int, is_active: bool) -> Rule | None:
        rule = await self.get_for_owner(owner_user_id, rule_id)
        if rule is None:
            return None
        rule.is_active = is_active
        await self.session.flush()
        return rule

    async def update_mode(self, owner_user_id: int, rule_id: int, mode: str) -> Rule | None:
        rule = await self.get_for_owner(owner_user_id, rule_id)
        if rule is None:
            return None
        rule.mode = mode
        await self.session.flush()
        return rule

    async def update_keywords(
        self,
        owner_user_id: int,
        rule_id: int,
        keywords: list[str],
    ) -> Rule | None:
        rule = await self.get_for_owner(owner_user_id, rule_id)
        if rule is None:
            return None
        rule.keywords = keywords
        await self.session.flush()
        return rule

    async def update_replies(
        self,
        owner_user_id: int,
        rule_id: int,
        replies: list[str],
    ) -> Rule | None:
        rule = await self.get_for_owner(owner_user_id, rule_id)
        if rule is None:
            return None
        rule.replies = replies
        await self.session.flush()
        return rule

    async def update_cooldown(
        self,
        owner_user_id: int,
        rule_id: int,
        cooldown_seconds: int,
    ) -> Rule | None:
        rule = await self.get_for_owner(owner_user_id, rule_id)
        if rule is None:
            return None
        rule.cooldown_seconds = cooldown_seconds
        await self.session.flush()
        return rule

    async def delete_for_owner(self, owner_user_id: int, rule_id: int) -> bool:
        stmt = delete(Rule).where(Rule.owner_user_id == owner_user_id, Rule.id == rule_id)
        result = await self.session.execute(stmt)
        return bool(result.rowcount)


class TriggerLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def latest_triggered_at(
        self, *, owner_user_id: int, rule_id: int, original_chat_id: int
    ) -> datetime | None:
        stmt = (
            select(TriggerLog.triggered_at)
            .where(
                TriggerLog.owner_user_id == owner_user_id,
                TriggerLog.rule_id == rule_id,
                TriggerLog.original_chat_id == original_chat_id,
            )
            .order_by(desc(TriggerLog.triggered_at))
            .limit(1)
        )
        return await self.session.scalar(stmt)

    async def create(
        self,
        *,
        owner_user_id: int,
        rule_id: int,
        original_chat_id: int,
        original_message_id: int | None,
        business_connection_id: str,
    ) -> TriggerLog:
        log = TriggerLog(
            owner_user_id=owner_user_id,
            rule_id=rule_id,
            original_chat_id=original_chat_id,
            original_message_id=original_message_id,
            business_connection_id=business_connection_id,
        )
        self.session.add(log)
        await self.session.flush()
        return log


class PendingReplyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        owner_user_id: int,
        rule_id: int,
        original_chat_id: int,
        original_message_id: int | None,
        business_connection_id: str,
        reply_options: list[str],
        incoming_message_text: str,
        sender_display_name: str | None,
    ) -> PendingReply:
        pending = PendingReply(
            owner_user_id=owner_user_id,
            rule_id=rule_id,
            original_chat_id=original_chat_id,
            original_message_id=original_message_id,
            business_connection_id=business_connection_id,
            reply_options=reply_options,
            incoming_message_text=incoming_message_text,
            sender_display_name=sender_display_name,
        )
        self.session.add(pending)
        await self.session.flush()
        return pending

    async def get_for_owner(self, owner_user_id: int, pending_reply_id: int) -> PendingReply | None:
        stmt = select(PendingReply).where(
            PendingReply.owner_user_id == owner_user_id,
            PendingReply.id == pending_reply_id,
        )
        return await self.session.scalar(stmt)

    async def set_control_message_id(self, pending_reply_id: int, control_message_id: int) -> None:
        pending = await self.session.get(PendingReply, pending_reply_id)
        if pending is not None:
            pending.control_message_id = control_message_id
            await self.session.flush()

    async def set_status(self, pending: PendingReply, status: str) -> None:
        pending.status = status
        await self.session.flush()
