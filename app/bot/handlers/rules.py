from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import Rule
from app.bot.db.repositories import OwnerRepository, RuleRepository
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


async def _ensure_owner(message: Message, session: AsyncSession) -> int | None:
    if message.from_user is None:
        return None
    await OwnerRepository(session).upsert(
        telegram_user_id=message.from_user.id,
        first_name=message.from_user.first_name,
        username=message.from_user.username,
    )
    return message.from_user.id


def _format_rule(rule: Rule) -> str:
    status = "active" if rule.is_active else "disabled"
    keywords = ", ".join(rule.keywords) or "-"
    replies = "\n".join(f"{index + 1}. {reply}" for index, reply in enumerate(rule.replies))
    return (
        f"Rule #{rule.id}: {rule.name}\n"
        f"Status: {status}\n"
        f"Mode: {rule.mode}\n"
        f"Priority: {rule.priority}\n"
        f"Cooldown: {rule.cooldown_seconds // 60} min\n\n"
        f"Keywords:\n{keywords}\n\n"
        f"Replies:\n{replies or '-'}"
    )


def _rules_overview(rules: list[Rule]) -> str:
    if not rules:
        return "You do not have rules yet. Add your first rule."
    lines = ["Your rules:"]
    for rule in rules:
        status = "on" if rule.is_active else "off"
        lines.append(f"#{rule.id} [{status}] {rule.name} - {len(rule.keywords)} keywords")
    return "\n".join(lines)


@router.message(Command("rules"))
@router.message(F.text == "Rules")
async def rules_home(message: Message, session: AsyncSession) -> None:
    owner_id = await _ensure_owner(message, session)
    if owner_id is None:
        return
    rules = await RuleRepository(session).list_for_owner(owner_id)
    keyboard = rules_list_keyboard(rules) if rules else rules_home_keyboard()
    await message.answer(_rules_overview(rules), reply_markup=keyboard)


@router.message(Command("cancel"))
async def cancel_flow(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Cancelled.")


@router.message(F.text == "Add rule")
async def add_rule_from_button(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await _ensure_owner(message, session)
    await state.set_state(AddRuleState.name)
    await message.answer("Rule name? Example: Price")


@router.callback_query(F.data == "rules_add")
async def add_rule_from_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AddRuleState.name)
    if callback.message:
        await callback.message.answer("Rule name? Example: Price")
    await callback.answer()


@router.callback_query(F.data == "rules_list")
async def list_rules_callback(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.from_user is None or callback.message is None:
        await callback.answer()
        return
    rules = await RuleRepository(session).list_for_owner(callback.from_user.id)
    await callback.message.edit_text(
        _rules_overview(rules),
        reply_markup=rules_list_keyboard(rules),
    )
    await callback.answer()


@router.message(AddRuleState.name)
async def add_rule_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if not name:
        await message.answer("Please send a rule name.")
        return
    await state.update_data(name=name[:120])
    await state.set_state(AddRuleState.keywords)
    await message.answer(
        "Send keywords separated by commas.\nExample: price, cost, how much, ціна"
    )


@router.message(AddRuleState.keywords)
async def add_rule_keywords(message: Message, state: FSMContext) -> None:
    keywords = parse_keywords(message.text or "")
    if not keywords:
        await message.answer("Please send at least one keyword.")
        return
    await state.update_data(keywords=keywords)
    await state.set_state(AddRuleState.replies)
    await message.answer(
        "Send reply options, one per line.\n\n"
        "Example:\n"
        "Hi {name}, please send me the details.\n"
        "I can estimate it after a short description."
    )


@router.message(AddRuleState.replies)
async def add_rule_replies(message: Message, state: FSMContext) -> None:
    replies = parse_replies(message.text or "")
    if not replies:
        await message.answer("Please send at least one reply option.")
        return
    await state.update_data(replies=replies)
    await state.set_state(AddRuleState.mode)
    await message.answer("Choose rule mode:", reply_markup=mode_keyboard())


@router.callback_query(AddRuleState.mode, F.data.startswith("add_rule_mode:"))
async def add_rule_mode(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    if callback.from_user is None:
        await callback.answer()
        return
    selected_mode = (callback.data or "").split(":", maxsplit=1)[1]
    mode = "suggest"
    data = await state.get_data()
    rule = await RuleRepository(session).create(
        owner_user_id=callback.from_user.id,
        name=str(data["name"]),
        keywords=list(data["keywords"]),
        replies=list(data["replies"]),
        mode=mode,
    )
    await state.clear()
    note = "\n\nAuto-send is disabled in this MVP, so the rule was saved as suggest-only."
    text = f"Saved rule.\n\n{_format_rule(rule)}"
    if selected_mode == "auto":
        text += note
    if callback.message:
        await callback.message.answer(text, reply_markup=rule_detail_keyboard(rule))
    await callback.answer()


@router.callback_query(F.data.startswith("rule_view:"))
async def view_rule(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    rule = await RuleRepository(session).get_for_owner(callback.from_user.id, rule_id)
    if rule is None:
        await callback.answer("Rule not found.", show_alert=True)
        return
    await callback.message.edit_text(_format_rule(rule), reply_markup=rule_detail_keyboard(rule))
    await callback.answer()


@router.callback_query(F.data.startswith("rule_toggle:"))
async def toggle_rule(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    repo = RuleRepository(session)
    rule = await repo.get_for_owner(callback.from_user.id, rule_id)
    if rule is None:
        await callback.answer("Rule not found.", show_alert=True)
        return
    rule = await repo.set_active(callback.from_user.id, rule_id, not rule.is_active)
    if rule is not None:
        await callback.message.edit_text(
            _format_rule(rule),
            reply_markup=rule_detail_keyboard(rule),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("rule_delete:"))
async def delete_rule(callback: CallbackQuery, session: AsyncSession) -> None:
    if callback.message is None:
        await callback.answer()
        return
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    deleted = await RuleRepository(session).delete_for_owner(callback.from_user.id, rule_id)
    if not deleted:
        await callback.answer("Rule not found.", show_alert=True)
        return
    rules = await RuleRepository(session).list_for_owner(callback.from_user.id)
    await callback.message.edit_text(
        _rules_overview(rules),
        reply_markup=rules_list_keyboard(rules),
    )
    await callback.answer("Deleted.")


@router.callback_query(F.data.startswith("rule_edit_kw:"))
async def edit_keywords_start(callback: CallbackQuery, state: FSMContext) -> None:
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    await state.update_data(rule_id=rule_id)
    await state.set_state(EditRuleState.keywords)
    if callback.message:
        await callback.message.answer("Send new keywords separated by commas.")
    await callback.answer()


@router.message(EditRuleState.keywords)
async def edit_keywords_finish(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner_id = await _ensure_owner(message, session)
    if owner_id is None:
        return
    keywords = parse_keywords(message.text or "")
    if not keywords:
        await message.answer("Please send at least one keyword.")
        return
    data = await state.get_data()
    rule = await RuleRepository(session).update_keywords(owner_id, int(data["rule_id"]), keywords)
    await state.clear()
    if rule is None:
        await message.answer("Rule not found.")
        return
    await message.answer(
        "Keywords updated.\n\n" + _format_rule(rule),
        reply_markup=rule_detail_keyboard(rule),
    )


@router.callback_query(F.data.startswith("rule_edit_replies:"))
async def edit_replies_start(callback: CallbackQuery, state: FSMContext) -> None:
    rule_id = int((callback.data or "").split(":", maxsplit=1)[1])
    await state.update_data(rule_id=rule_id)
    await state.set_state(EditRuleState.replies)
    if callback.message:
        await callback.message.answer("Send new reply options, one per line.")
    await callback.answer()


@router.message(EditRuleState.replies)
async def edit_replies_finish(message: Message, state: FSMContext, session: AsyncSession) -> None:
    owner_id = await _ensure_owner(message, session)
    if owner_id is None:
        return
    replies = parse_replies(message.text or "")
    if not replies:
        await message.answer("Please send at least one reply option.")
        return
    data = await state.get_data()
    rule = await RuleRepository(session).update_replies(owner_id, int(data["rule_id"]), replies)
    await state.clear()
    if rule is None:
        await message.answer("Rule not found.")
        return
    await message.answer(
        "Replies updated.\n\n" + _format_rule(rule),
        reply_markup=rule_detail_keyboard(rule),
    )
