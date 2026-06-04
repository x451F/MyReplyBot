from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import Owner
from app.bot.db.repositories import OwnerRepository
from app.bot.i18n import t, texts_for_key
from app.bot.keyboards.main import language_keyboard, main_menu_keyboard
from app.bot.services.demo_rules import seed_demo_rules

router = Router(name=__name__)


async def _upsert_owner(message: Message, session: AsyncSession) -> Owner | None:
    if message.from_user is None:
        return None
    return await OwnerRepository(session).upsert(
        telegram_user_id=message.from_user.id,
        first_name=message.from_user.first_name,
        username=message.from_user.username,
        language_code=message.from_user.language_code,
    )


@router.message(CommandStart())
async def start(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    language_code = owner.language_code if owner else None
    await message.answer(
        t(language_code, "start"),
        reply_markup=main_menu_keyboard(language_code),
    )


@router.message(Command("help"))
@router.message(F.text.in_(texts_for_key("btn_help")))
async def help_command(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    language_code = owner.language_code if owner else None
    await message.answer(
        t(language_code, "help"),
        reply_markup=main_menu_keyboard(language_code),
    )


@router.message(Command("privacy"))
@router.message(F.text.in_(texts_for_key("btn_privacy")))
async def privacy(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    language_code = owner.language_code if owner else None
    await message.answer(t(language_code, "privacy"))


@router.message(Command("pause"))
@router.message(F.text.in_(texts_for_key("btn_pause")))
async def pause(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    if owner is None:
        return
    await OwnerRepository(session).set_paused(owner.telegram_user_id, True)
    await message.answer(t(owner.language_code, "paused"))


@router.message(Command("resume"))
@router.message(F.text.in_(texts_for_key("btn_resume")))
async def resume(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    if owner is None:
        return
    await OwnerRepository(session).set_paused(owner.telegram_user_id, False)
    await message.answer(t(owner.language_code, "resumed"))


@router.message(Command("seed_demo_rules"))
async def seed_demo(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    if owner is None:
        return
    created = await seed_demo_rules(session, owner.telegram_user_id, owner.language_code)
    if not created:
        await message.answer(t(owner.language_code, "demo_exists"))
        return
    await message.answer(t(owner.language_code, "demo_created", count=len(created)))


@router.message(Command("language"))
@router.message(F.text.in_(texts_for_key("btn_language")))
async def choose_language(message: Message, session: AsyncSession) -> None:
    owner = await _upsert_owner(message, session)
    language_code = owner.language_code if owner else None
    await message.answer(
        t(language_code, "choose_language"),
        reply_markup=language_keyboard(),
    )


@router.callback_query(F.data.startswith("set_lang:"))
async def set_language(callback: CallbackQuery, session: AsyncSession) -> None:
    language_code = (callback.data or "").split(":", maxsplit=1)[1]
    owner = await OwnerRepository(session).set_language(callback.from_user.id, language_code)
    if callback.message:
        await callback.message.answer(
            t(owner.language_code, "language_updated"),
            reply_markup=main_menu_keyboard(owner.language_code),
        )
    await callback.answer()
