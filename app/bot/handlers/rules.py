from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import Owner, Rule
from app.bot.db.repositories import OwnerRepository, RuleRepository
from app.bot.i18n import t, texts_for_key
from app.bot.keyboards.rules import (
    mode_keyboard,
    rule_detail_keyboard,
    rules_home_keyboard,
    rules_list_keyboard,
)
from app.bot.services.rule_matcher import parse_keywords, parse_replies

router = Router(name=__name__)


class AddRuleState(StatesGroup):
    name = State()
    keywords = State()
    replies = State()
    mode = State()


class EditRuleState(StatesGroup):
    keywords = State()
    replies = State()
    cooldown = State()


async def _ensure_owner(message: Message, session: AsyncSession) -> Owner | None:
    if message.from_user is None:
        return None
    return await OwnerRepository(session).upsert(
        telegram_user_id=message.from_user.id,
        first_name=message.from_user.first_name,
        username=message.from_user.username,
        language_code=message.from_user.language_code,
    )


async def _owner_language(session: AsyncSession, owner_user_id: int) -> str | None:
    owner = await OwnerRepository(session).get(owner_user_id)
    return owner.language_code if owner else None


def _format_rule(rule: Rule, language_code: str | None = None) -> str:
    status_key = "rule_status_active" if rule.is_active else "rule_status_disabled"
    status = t(language_code, status_key)
    status_icon = "✅" if rule.is_active else "⏸"
    mode_key = "mode_auto" if rule.mode == "auto" else "mode_suggest"
    mode_icon = "🤖" if rule.mode == "auto" else "👀"
    keywords = ", ".join(rule.keywords) or "-"
    replies = "\n".join(f"{index + 1}. {reply}" for index, reply in enumerate(rule.replies))
    return t(
        language_code,
        "rule_detail",
        id=rule.id,
        name=rule.name,
        status=status,
        status_icon=status_icon,
        mode_label=t(language_code, mode_key),
        mode_icon=mode_icon,
        priority=rule.priority,
        cooldown_minutes=rule.cooldown_seconds // 60,
        keywords=keywords,
        replies=replies or "-",
    )


def _rules_overview(rules: list[Rule], language_code: str | None = None) -> str:
    if not rules:
        return t(language_code, "no_rules")
    lines = [t(language_code, "rules_title")]
    for rule in rules:
        status_key = "rule_status_on" if rule.is_active else "rule_status_off"
        lines.append(
            t(
                language_code,
                "rule_list_item",
                id=rule.id,
                status=t(language_code, status_key),
                name=rule.name,
                count=len(rule.keywords),
            )
        )
    return "\n".join(lines)


@router.message(Command("rules"))
@router.message(F.text.in_(texts_for_key("btn_rules")))
async def rules_home(message: Message, session: AsyncSession) -> None:
    owner = await _ensure_owner(message, session)
    if owner is None:
        return
    rules = await RuleRepository(session).list_for_owner(owner.telegram_user_id)
    keyboard = (
        rules_list_keyboard(rules, owner.language_code)
        if rules
        else rules_home_keyboard(owner.language_code)
    )
    await message.answer(_rules_overview(rules, owner.language_code), reply_markup=keyboard)


@router.message(Command("cancel"))
async def cancel_flow(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    language_code = None
    if message.from_user:
        language_code = await _owner_language(session, message.from_user.id)
    await message.answer(t(language_code, "cancelled"))


@router.message(F.text.in_(texts_for_key("btn_add_rule")))
async def add_rule_from_button(message: Message, session: AsyncSession, state: FSMContext) -> None:
    owner = await _ensure_owner(message, session)
    language_code = owner.language_code if owner else None
    await state.update_data(language_code=language_code)
    await state.set_state(AddRuleState.name)
    await message.answer(t(language_code, "ask_rule_name"))


@router.callback_query(F.data == "rules_add")
async def add_rule_from_callback(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    language_code = await _owner_language(session, callback.from_user.id)
    await state.update_data(language_code=language_code)
    await state.set_state(AddRuleState.name)
    if callback.message:
        await callback.message.answer(t(language_code, "ask_rule_name"))
    await callback.answer()


@router.callback_query(F.data == "rules_list")
async def list_rules_callback(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.from_user is None or callback.message is None:
        await callback.answer()
        return
    language_code = await _owner_language(session, callback.from_user.id)
    rules = await RuleRepository(session).list_for_owner(callback.from_user.id)
    await callback.message.edit_text(
        _rules_overview(rules, language_code),
        reply_markup=rules_list_keyboard(rules, language_code),
    )
    await callback.answer()


@router.message(AddRuleState.name)
async def add_rule_name(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner = await _ensure_owner(message, session)
    language_code = owner.language_code if owner else None
    name = (message.text or "").strip()
    if not name:
        await message.answer(t(language_code, "empty_rule_name"))
        return
    await state.update_data(name=name[:120], language_code=language_code)
    await state.set_state(AddRuleState.keywords)
    await message.answer(t(language_code, "ask_keywords"))


@router.message(AddRuleState.keywords)
async def add_rule_keywords(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner = await _ensure_owner(message, session)
    language_code = owner.language_code if owner else None
    keywords = parse_keywords(message.text or "")
    if not keywords:
        await message.answer(t(language_code, "empty_keywords"))
        return
    await state.update_data(keywords=keywords, language_code=language_code)
    await state.set_state(AddRuleState.replies)
    await message.answer(t(language_code, "ask_replies"))


@router.message(AddRuleState.replies)
async def add_rule_replies(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner = await _ensure_owner(message, session)
    language_code = owner.language_code if owner else None
    replies = parse_replies(message.text or "")
    if not replies:
        await message.answer(t(language_code, "empty_replies"))
        return
    await state.update_data(replies=replies, language_code=language_code)
    await state.set_state(AddRuleState.mode)
    await message.answer(t(language_code, "choose_mode"), reply_markup=mode_keyboard(language_code))


@router.callback_query(AddRuleState.mode, F.data.startswith("add_rule_mode:"))
async def add_rule_mode(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    if callback.from_user is None:
        await callback.answer()
        return
    selected_mode = (callback.data or "").split(":", maxsplit=1)[1]
    mode = selected_mode if selected_mode in {"suggest", "auto"} else "suggest"
    data = await state.get_data()
    language_code = str(
        data.get("language_code")
        or await _owner_language(session, callback.from_user.id)
    )
    rule = await RuleRepository(session).create(
        owner_user_id=callback.from_user.id,
        name=str(data["name"]),
        keywords=list(data["keywords"]),
        replies=list(data["replies"]),
        mode=mode,
    )
    await state.clear()
    note = "\n\n" + t(language_code, "auto_note")
    text = f"{t(language_code, 'saved_rule')}\n\n{_format_rule(rule, language_code)}"
    if mode == "auto":
        text += note
    if callback.message:
        await callback.message.answer(text, reply_markup=rule_detail_keyboard(rule, language_code))
    await callback.answer()


@router.callback_query(F.data.startswith("rule_view:"))
async def view_rule(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    rule = await RuleRepository(session).get_for_owner(callback.from_user.id, rule_id)
    if rule is None:
        await callback.answer(t(language_code, "rule_not_found"), show_alert=True)
        return
    await callback.message.edit_text(
        _format_rule(rule, language_code),
        reply_markup=rule_detail_keyboard(rule, language_code),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("rule_toggle:"))
async def toggle_rule(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    repo = RuleRepository(session)
    rule = await repo.get_for_owner(callback.from_user.id, rule_id)
    if rule is None:
        await callback.answer(t(language_code, "rule_not_found"), show_alert=True)
        return
    rule = await repo.set_active(callback.from_user.id, rule_id, not rule.is_active)
    if rule is not None:
        await callback.message.edit_text(
            _format_rule(rule, language_code),
            reply_markup=rule_detail_keyboard(rule, language_code),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("rule_toggle_mode:"))
async def toggle_rule_mode(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    repo = RuleRepository(session)
    rule = await repo.get_for_owner(callback.from_user.id, rule_id)
    if rule is None:
        await callback.answer(t(language_code, "rule_not_found"), show_alert=True)
        return
    next_mode = "suggest" if rule.mode == "auto" else "auto"
    rule = await repo.update_mode(callback.from_user.id, rule_id, next_mode)
    if rule is not None:
        await callback.message.edit_text(
            _format_rule(rule, language_code),
            reply_markup=rule_detail_keyboard(rule, language_code),
        )
    await callback.answer(t(language_code, "mode_updated"))


@router.callback_query(F.data.startswith("rule_delete:"))
async def delete_rule(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    deleted = await RuleRepository(session).delete_for_owner(callback.from_user.id, rule_id)
    if not deleted:
        await callback.answer(t(language_code, "rule_not_found"), show_alert=True)
        return
    rules = await RuleRepository(session).list_for_owner(callback.from_user.id)
    await callback.message.edit_text(
        _rules_overview(rules, language_code),
        reply_markup=rules_list_keyboard(rules, language_code),
    )
    await callback.answer(t(language_code, "deleted"))


@router.callback_query(F.data.startswith("rule_edit_kw:"))
async def edit_keywords_start(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    await state.update_data(rule_id=rule_id, language_code=language_code)
    await state.set_state(EditRuleState.keywords)
    if callback.message:
        await callback.message.answer(t(language_code, "ask_new_keywords"))
    await callback.answer()


@router.message(EditRuleState.keywords)
async def edit_keywords_finish(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner = await _ensure_owner(message, session)
    if owner is None:
        return
    keywords = parse_keywords(message.text or "")
    if not keywords:
        await message.answer(t(owner.language_code, "empty_keywords"))
        return
    data = await state.get_data()
    rule = await RuleRepository(session).update_keywords(
        owner.telegram_user_id,
        int(data["rule_id"]),
        keywords,
    )
    await state.clear()
    if rule is None:
        await message.answer(t(owner.language_code, "rule_not_found"))
        return
    await message.answer(
        t(owner.language_code, "keywords_updated")
        + "\n\n"
        + _format_rule(rule, owner.language_code),
        reply_markup=rule_detail_keyboard(rule, owner.language_code),
    )


@router.callback_query(F.data.startswith("rule_edit_replies:"))
async def edit_replies_start(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    await state.update_data(rule_id=rule_id, language_code=language_code)
    await state.set_state(EditRuleState.replies)
    if callback.message:
        await callback.message.answer(t(language_code, "ask_new_replies"))
    await callback.answer()


@router.message(EditRuleState.replies)
async def edit_replies_finish(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner = await _ensure_owner(message, session)
    if owner is None:
        return
    replies = parse_replies(message.text or "")
    if not replies:
        await message.answer(t(owner.language_code, "empty_replies"))
        return
    data = await state.get_data()
    rule = await RuleRepository(session).update_replies(
        owner.telegram_user_id,
        int(data["rule_id"]),
        replies,
    )
    await state.clear()
    if rule is None:
        await message.answer(t(owner.language_code, "rule_not_found"))
        return
    await message.answer(
        t(owner.language_code, "replies_updated")
        + "\n\n"
        + _format_rule(rule, owner.language_code),
        reply_markup=rule_detail_keyboard(rule, owner.language_code),
    )


@router.callback_query(F.data.startswith("rule_edit_cooldown:"))
async def edit_cooldown_start(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    language_code = await _owner_language(session, callback.from_user.id)
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    await state.update_data(rule_id=rule_id, language_code=language_code)
    await state.set_state(EditRuleState.cooldown)
    if callback.message:
        await callback.message.answer(t(language_code, "ask_new_cooldown"))
    await callback.answer()


@router.message(EditRuleState.cooldown)
async def edit_cooldown_finish(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    owner = await _ensure_owner(message, session)
    if owner is None:
        return

    raw_value = (message.text or "").strip()
    try:
        cooldown_minutes = int(raw_value)
    except ValueError:
        await message.answer(t(owner.language_code, "invalid_cooldown"))
        return

    if cooldown_minutes < 0 or cooldown_minutes > 10080:
        await message.answer(t(owner.language_code, "invalid_cooldown"))
        return

    data = await state.get_data()
    rule = await RuleRepository(session).update_cooldown(
        owner.telegram_user_id,
        int(data["rule_id"]),
        cooldown_minutes * 60,
    )
    await state.clear()
    if rule is None:
        await message.answer(t(owner.language_code, "rule_not_found"))
        return
    await message.answer(
        t(owner.language_code, "cooldown_updated")
        + "\n\n"
        + _format_rule(rule, owner.language_code),
        reply_markup=rule_detail_keyboard(rule, owner.language_code),
    )
