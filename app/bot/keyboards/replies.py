from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def _button_preview(text: str, limit: int = 36) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return f"{compact[: limit - 3]}..."


def reply_options_keyboard(pending_reply_id: int, replies: list[str]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"Send {index + 1}: {_button_preview(reply)}",
                callback_data=f"send_reply:{pending_reply_id}:{index}",
            )
        ]
        for index, reply in enumerate(replies)
    ]
    rows.append(
        [InlineKeyboardButton(text="Ignore", callback_data=f"ignore_reply:{pending_reply_id}")]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)
