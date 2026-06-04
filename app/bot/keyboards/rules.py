from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.db.models import Rule
from app.bot.i18n import t


def rules_home_keyboard(language_code: str | None = None) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_add_rule"),
                    callback_data="rules_add",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_list_rules"),
                    callback_data="rules_list",
                )
            ],
        ]
    )


def rules_list_keyboard(
    rules: list[Rule],
    language_code: str | None = None,
) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=(
                    "["
                    + t(
                        language_code,
                        "rule_status_on" if rule.is_active else "rule_status_off",
                    )
                    + "] "
                    f"{rule.name}"
                ),
                callback_data=f"rule_view:{rule.id}",
            )
        ]
        for rule in rules
    ]
    rows.append(
        [
            InlineKeyboardButton(
                text=t(language_code, "inline_add_rule"),
                callback_data="rules_add",
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def rule_detail_keyboard(rule: Rule, language_code: str | None = None) -> InlineKeyboardMarkup:
    toggle_key = "inline_disable" if rule.is_active else "inline_enable"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(language_code, toggle_key),
                    callback_data=f"rule_toggle:{rule.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_edit_keywords"),
                    callback_data=f"rule_edit_kw:{rule.id}",
                ),
                InlineKeyboardButton(
                    text=t(language_code, "inline_edit_replies"),
                    callback_data=f"rule_edit_replies:{rule.id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_edit_cooldown"),
                    callback_data=f"rule_edit_cooldown:{rule.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_switch_mode"),
                    callback_data=f"rule_toggle_mode:{rule.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_delete"),
                    callback_data=f"rule_delete:{rule.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_back_to_list"),
                    callback_data="rules_list",
                )
            ],
        ]
    )


def mode_keyboard(language_code: str | None = None) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_suggest_only"),
                    callback_data="add_rule_mode:suggest",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(language_code, "inline_auto_disabled"),
                    callback_data="add_rule_mode:auto",
                )
            ],
        ]
    )
