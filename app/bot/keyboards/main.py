from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Rules"), KeyboardButton(text="Add rule")],
            [KeyboardButton(text="Pause"), KeyboardButton(text="Resume")],
            [KeyboardButton(text="Help"), KeyboardButton(text="Privacy")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Manage reply rules",
    )
