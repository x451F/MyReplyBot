from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.repositories import OwnerRepository
from app.bot.keyboards.main import main_menu_keyboard
from app.bot.services.demo_rules import seed_demo_rules

router = Router(name=__name__)


async def _upsert_owner(message: Message, session: AsyncSession) -> int | None:
    if message.from_user is None:
        return None
    await OwnerRepository(session).upsert(
        telegram_user_id=message.from_user.id,
        first_name=message.from_user.first_name,
        username=message.from_user.username,
    )
    return message.from_user.id


@router.message(CommandStart())
async def start(message: Message, session: AsyncSession) -> None:
    await _upsert_owner(message, session)
    await message.answer(
        "Private Reply Rules Assistant\n\n"
        "This bot helps you respond faster to private Telegram messages connected through "
        "Telegram Business/Profile automation.\n\n"
        "You create simple rules with keywords and prepared replies. When someone writes a "
        "matching private message, I show you reply buttons. You choose what to send.\n\n"
        "The MVP does not auto-send replies by default.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(Command("help"))
@router.message(F.text == "Help")
async def help_command(message: Message, session: AsyncSession) -> None:
    await _upsert_owner(message, session)
    await message.answer(
        "Commands:\n"
        "/rules - manage trigger rules\n"
        "/pause - stop processing business messages\n"
        "/resume - start processing business messages again\n"
        "/privacy - see what data is stored\n"
        "/seed_demo_rules - add example rules\n\n"
        "Connect the bot in Telegram Business/Profile automation settings, then create rules. "
        "When a private incoming message matches a rule, you will receive one-tap reply options.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(Command("privacy"))
@router.message(F.text == "Privacy")
async def privacy(message: Message, session: AsyncSession) -> None:
    await _upsert_owner(message, session)
    await message.answer(
        "Privacy summary:\n"
        "- I store your Telegram user ID, business connection ID, rules, and cooldown logs.\n"
        "- For pending suggestions, I store the original text, sender display name, chat ID, "
        "and reply options so your button click can send the correct reply.\n"
        "- I do not log full private message texts at INFO level.\n"
        "- Use /pause to stop processing business messages. Use /resume to enable it again."
    )


@router.message(Command("pause"))
@router.message(F.text == "Pause")
async def pause(message: Message, session: AsyncSession) -> None:
    owner_id = await _upsert_owner(message, session)
    if owner_id is None:
        return
    await OwnerRepository(session).set_paused(owner_id, True)
    await message.answer("Paused. Matching private business messages will not create suggestions.")


@router.message(Command("resume"))
@router.message(F.text == "Resume")
async def resume(message: Message, session: AsyncSession) -> None:
    owner_id = await _upsert_owner(message, session)
    if owner_id is None:
        return
    await OwnerRepository(session).set_paused(owner_id, False)
    await message.answer(
        "Resumed. Matching private business messages can create suggestions again."
    )


@router.message(Command("seed_demo_rules"))
async def seed_demo(message: Message, session: AsyncSession) -> None:
    owner_id = await _upsert_owner(message, session)
    if owner_id is None:
        return
    created = await seed_demo_rules(session, owner_id)
    if not created:
        await message.answer("Demo rules already exist.")
        return
    await message.answer(f"Created {len(created)} demo rules. Open /rules to review them.")
