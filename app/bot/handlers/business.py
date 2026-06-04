from __future__ import annotations

import logging
from typing import Any

from aiogram import Bot, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import BusinessConnection as TelegramBusinessConnection
from aiogram.types import Message, User
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import BusinessConnection
from app.bot.db.repositories import (
    BusinessConnectionRepository,
    OwnerRepository,
    PendingReplyRepository,
    RuleRepository,
    TriggerLogRepository,
)
from app.bot.i18n import t
from app.bot.keyboards.replies import reply_options_keyboard
from app.bot.services.cooldown import CooldownService
from app.bot.services.rule_matcher import RuleMatcher
from app.bot.services.template_renderer import TemplateRenderer

logger = logging.getLogger(__name__)
router = Router(name=__name__)


def _model_dump(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json", exclude_none=True)
    return None


def _display_name(user: User | None) -> str | None:
    if user is None:
        return None
    full_name = " ".join(part for part in [user.first_name, user.last_name] if part)
    return full_name or user.username


def _truncate(text: str, limit: int = 1200) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


async def _hydrate_missing_connection(
    bot: Bot,
    session: AsyncSession,
    business_connection_id: str,
) -> BusinessConnection | None:
    try:
        connection = await bot.get_business_connection(
            business_connection_id=business_connection_id
        )
    except TelegramAPIError as exc:
        logger.warning(
            "Unable to fetch missing business connection id=%s error=%s",
            business_connection_id,
            exc.__class__.__name__,
        )
        return None

    await OwnerRepository(session).upsert(
        telegram_user_id=connection.user.id,
        first_name=connection.user.first_name,
        username=connection.user.username,
        language_code=connection.user.language_code,
    )
    return await BusinessConnectionRepository(session).upsert(
        business_connection_id=connection.id,
        owner_user_id=connection.user.id,
        user_chat_id=connection.user_chat_id,
        is_enabled=connection.is_enabled,
        can_reply=connection.can_reply,
        rights=_model_dump(connection.rights),
        connected_at=connection.date,
    )


@router.business_connection()
async def business_connection(
    connection: TelegramBusinessConnection,
    session: AsyncSession,
) -> None:
    await OwnerRepository(session).upsert(
        telegram_user_id=connection.user.id,
        first_name=connection.user.first_name,
        username=connection.user.username,
        language_code=connection.user.language_code,
    )
    await BusinessConnectionRepository(session).upsert(
        business_connection_id=connection.id,
        owner_user_id=connection.user.id,
        user_chat_id=connection.user_chat_id,
        is_enabled=connection.is_enabled,
        can_reply=connection.can_reply,
        rights=_model_dump(connection.rights),
        connected_at=connection.date,
    )
    logger.info(
        "Business connection saved id=%s owner_user_id=%s enabled=%s can_reply=%s",
        connection.id,
        connection.user.id,
        connection.is_enabled,
        connection.can_reply,
    )


@router.business_message()
async def business_message(message: Message, bot: Bot, session: AsyncSession) -> None:
    connection_id = message.business_connection_id
    if not connection_id:
        return

    if not message.text:
        logger.debug("Ignoring non-text business message connection_id=%s", connection_id)
        return
    if message.chat.type != "private":
        logger.debug(
            "Ignoring non-private business message connection_id=%s chat_id=%s",
            connection_id,
            message.chat.id,
        )
        return
    if message.sender_business_bot is not None:
        logger.debug("Ignoring message from business bot connection_id=%s", connection_id)
        return

    connection_repo = BusinessConnectionRepository(session)
    connection = await connection_repo.get(connection_id)
    if connection is None:
        connection = await _hydrate_missing_connection(bot, session, connection_id)
        if connection is None:
            return

    if not connection.is_enabled:
        logger.info("Business connection disabled id=%s", connection_id)
        return
    if message.from_user and message.from_user.id == connection.owner_user_id:
        logger.debug(
            "Ignoring owner's own business message owner_user_id=%s",
            connection.owner_user_id,
        )
        return
    if message.from_user and message.from_user.is_bot:
        logger.debug(
            "Ignoring bot sender business message owner_user_id=%s",
            connection.owner_user_id,
        )
        return

    owner = await OwnerRepository(session).get(connection.owner_user_id)
    if owner is None or owner.is_paused:
        logger.info("Owner paused or missing owner_user_id=%s", connection.owner_user_id)
        return
    language_code = owner.language_code

    rules = await RuleRepository(session).list_for_owner(connection.owner_user_id, active_only=True)
    match = RuleMatcher().match(message.text, rules)
    if match is None:
        return

    trigger_repo = TriggerLogRepository(session)
    latest = await trigger_repo.latest_triggered_at(
        owner_user_id=connection.owner_user_id,
        rule_id=match.rule.id,
        original_chat_id=message.chat.id,
    )
    if not CooldownService().is_allowed(latest, match.rule.cooldown_seconds):
        logger.info(
            "Cooldown skipped owner_user_id=%s rule_id=%s chat_id=%s",
            connection.owner_user_id,
            match.rule.id,
            message.chat.id,
        )
        return

    sender_name = _display_name(message.from_user)
    control_chat_id = connection.user_chat_id or connection.owner_user_id

    if match.rule.mode == "auto":
        selected_template = match.rule.replies[0]
        rendered = TemplateRenderer().render(
            selected_template,
            sender_name=sender_name,
            message_text=message.text,
            rule_name=match.rule.name,
        )
        try:
            await bot.send_message(
                chat_id=message.chat.id,
                text=rendered,
                business_connection_id=connection_id,
            )
        except TelegramAPIError as exc:
            logger.warning(
                "Failed to auto-send owner_user_id=%s rule_id=%s error=%s",
                connection.owner_user_id,
                match.rule.id,
                exc.__class__.__name__,
            )
            try:
                await bot.send_message(
                    chat_id=control_chat_id,
                    text=t(
                        language_code,
                        "send_failed",
                        error=exc.__class__.__name__,
                    ),
                )
            except TelegramAPIError:
                logger.warning(
                    "Failed to notify owner about auto-send failure owner_user_id=%s",
                    connection.owner_user_id,
                )
            return

        await trigger_repo.create(
            owner_user_id=connection.owner_user_id,
            rule_id=match.rule.id,
            original_chat_id=message.chat.id,
            original_message_id=message.message_id,
            business_connection_id=connection_id,
        )
        try:
            await bot.send_message(
                chat_id=control_chat_id,
                text=t(
                    language_code,
                    "auto_sent_card",
                    rule=match.rule.name,
                    sender=sender_name or t(language_code, "unknown_sender"),
                    reply=_truncate(rendered, limit=900),
                ),
            )
        except TelegramAPIError:
            logger.warning(
                "Failed to notify owner about auto-send owner_user_id=%s rule_id=%s",
                connection.owner_user_id,
                match.rule.id,
            )
        logger.info(
            "Auto-reply sent owner_user_id=%s rule_id=%s",
            connection.owner_user_id,
            match.rule.id,
        )
        return

    pending_repo = PendingReplyRepository(session)
    pending = await pending_repo.create(
        owner_user_id=connection.owner_user_id,
        rule_id=match.rule.id,
        original_chat_id=message.chat.id,
        original_message_id=message.message_id,
        business_connection_id=connection_id,
        reply_options=list(match.rule.replies),
        incoming_message_text=message.text,
        sender_display_name=sender_name,
    )

    card = t(
        language_code,
        "suggestion_card",
        rule=match.rule.name,
        sender=sender_name or t(language_code, "unknown_sender"),
        message=_truncate(message.text),
    )
    try:
        sent = await bot.send_message(
            chat_id=control_chat_id,
            text=card,
            reply_markup=reply_options_keyboard(
                pending.id,
                pending.reply_options,
                language_code,
            ),
        )
    except TelegramAPIError as exc:
        logger.warning(
            "Failed to send suggestion owner_user_id=%s rule_id=%s error=%s",
            connection.owner_user_id,
            match.rule.id,
            exc.__class__.__name__,
        )
        await pending_repo.set_status(pending, "expired")
        return

    await pending_repo.set_control_message_id(pending.id, sent.message_id)
    await trigger_repo.create(
        owner_user_id=connection.owner_user_id,
        rule_id=match.rule.id,
        original_chat_id=message.chat.id,
        original_message_id=message.message_id,
        business_connection_id=connection_id,
    )
    logger.info(
        "Suggestion sent owner_user_id=%s rule_id=%s pending_reply_id=%s",
        connection.owner_user_id,
        match.rule.id,
        pending.id,
    )
