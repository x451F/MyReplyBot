from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from app.bot.i18n import SUPPORTED_LANGUAGES, t


LANGUAGE_LABELS = {
    "en": "🇬🇧 English",
    "uk": "🇺🇦 Українська",
    "fr": "🇫🇷 Français",
}


def main_menu_keyboard(language_code: str | None = None) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(language_code, "btn_rules")),
                KeyboardButton(text=t(language_code, "btn_add_rule")),
            ],
            [
                KeyboardButton(text=t(language_code, "btn_pause")),
                KeyboardButton(text=t(language_code, "btn_resume")),
            ],
            [
                KeyboardButton(text=t(language_code, "btn_help")),
                KeyboardButton(text=t(language_code, "btn_privacy")),
                KeyboardButton(text=t(language_code, "btn_language")),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder=t(language_code, "menu_placeholder"),
    )


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=LANGUAGE_LABELS[language],
                    callback_data=f"set_lang:{language}",
                )
            ]
            for language in SUPPORTED_LANGUAGES
        ]
    )
