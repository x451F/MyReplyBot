from __future__ import annotations

from aiogram import Bot, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.repositories import OwnerRepository, PendingReplyRepository, RuleRepository
from app.bot.i18n import t
from app.bot.services.template_renderer import TemplateRenderer

router = Router(name=__name__)


def _truncate(text: str, limit: int = 900) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


async def _edit_or_confirm(callback: CallbackQuery, bot: Bot, text: str) -> None:
    if callback.message is not None:
        try:
            await callback.message.edit_text(text)
            return
        except TelegramAPIError:
            pass
    await bot.send_message(chat_id=callback.from_user.id, text=text)


async def _owner_language(session: AsyncSession, owner_user_id: int) -> str | None:
    owner = await OwnerRepository(session).get(owner_user_id)
    return owner.language_code if owner else None


@router.callback_query(lambda callback: callback.data and callback.data.startswith("send_reply:"))
async def send_reply_callback(callback: CallbackQuery, bot: Bot, session: AsyncSession) -> None:
    language_code = await _owner_language(session, callback.from_user.id)
    parts = (callback.data or "").split(":")
    if len(parts) != 3:
        await callback.answer(t(language_code, "invalid_button"), show_alert=True)
        return

    try:
        pending_reply_id = int(parts[1])
        reply_index = int(parts[2])
    except ValueError:
        await callback.answer(t(language_code, "invalid_button"), show_alert=True)
        return

    repo = PendingReplyRepository(session)
    pending = await repo.get_for_owner(callback.from_user.id, pending_reply_id)
    if pending is None:
        await callback.answer(t(language_code, "suggestion_not_found"), show_alert=True)
        return
    if pending.status != "pending":
        await callback.answer(
            t(language_code, "already_status", status=pending.status),
            show_alert=True,
        )
        return
    if reply_index < 0 or reply_index >= len(pending.reply_options):
        await callback.answer(t(language_code, "reply_option_not_found"), show_alert=True)
        return

    rule = await RuleRepository(session).get_for_owner(callback.from_user.id, pending.rule_id)
    selected_template = pending.reply_options[reply_index]
    rendered = TemplateRenderer().render(
        selected_template,
        sender_name=pending.sender_display_name,
        message_text=pending.incoming_message_text,
        rule_name=rule.name if rule else None,
    )

    try:
        await bot.send_message(
            chat_id=pending.original_chat_id,
            text=rendered,
            business_connection_id=pending.business_connection_id,
        )
    except TelegramAPIError as exc:
        await callback.answer(t(language_code, "telegram_send_failed_alert"), show_alert=True)
        await _edit_or_confirm(
            callback,
            bot,
            t(language_code, "send_failed", error=exc.__class__.__name__),
        )
        return

    await repo.set_status(pending, "sent")
    await _edit_or_confirm(
        callback,
        bot,
        t(language_code, "sent_reply", reply=_truncate(rendered)),
    )
    await callback.answer(t(language_code, "sent_alert"))


@router.callback_query(lambda callback: callback.data and callback.data.startswith("ignore_reply:"))
async def ignore_reply_callback(callback: CallbackQuery, bot: Bot, session: AsyncSession) -> None:
    language_code = await _owner_language(session, callback.from_user.id)
    parts = (callback.data or "").split(":")
    if len(parts) != 2:
        await callback.answer(t(language_code, "invalid_button"), show_alert=True)
        return

    try:
        pending_reply_id = int(parts[1])
    except ValueError:
        await callback.answer(t(language_code, "invalid_button"), show_alert=True)
        return

    repo = PendingReplyRepository(session)
    pending = await repo.get_for_owner(callback.from_user.id, pending_reply_id)
    if pending is None:
        await callback.answer(t(language_code, "suggestion_not_found"), show_alert=True)
        return
    if pending.status != "pending":
        await callback.answer(
            t(language_code, "already_status", status=pending.status),
            show_alert=True,
        )
        return

    await repo.set_status(pending, "ignored")
    await _edit_or_confirm(callback, bot, t(language_code, "ignored"))
    await callback.answer(t(language_code, "ignored_alert"))
