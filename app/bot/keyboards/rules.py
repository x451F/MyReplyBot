from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.db.models import Rule


def rules_home_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Add rule", callback_data="rules_add")],
            [InlineKeyboardButton(text="List rules", callback_data="rules_list")],
        ]
    )


def rules_list_keyboard(rules: list[Rule]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"{'[on]' if rule.is_active else '[off]'} {rule.name}",
                callback_data=f"rule_view:{rule.id}",
            )
        ]
        for rule in rules
    ]
    rows.append([InlineKeyboardButton(text="Add rule", callback_data="rules_add")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def rule_detail_keyboard(rule: Rule) -> InlineKeyboardMarkup:
    toggle_text = "Disable" if rule.is_active else "Enable"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=toggle_text, callback_data=f"rule_toggle:{rule.id}")],
            [
                InlineKeyboardButton(text="Edit keywords", callback_data=f"rule_edit_kw:{rule.id}"),
                InlineKeyboardButton(
                    text="Edit replies",
                    callback_data=f"rule_edit_replies:{rule.id}",
                ),
            ],
            [InlineKeyboardButton(text="Delete", callback_data=f"rule_delete:{rule.id}")],
            [InlineKeyboardButton(text="Back to list", callback_data="rules_list")],
        ]
    )


def mode_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Suggest only", callback_data="add_rule_mode:suggest")],
            [
                InlineKeyboardButton(
                    text="Auto-send (disabled in MVP)",
                    callback_data="add_rule_mode:auto",
                )
            ],
        ]
    )
