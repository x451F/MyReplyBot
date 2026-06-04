from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import Rule
from app.bot.db.repositories import RuleRepository


DEMO_RULES = [
    {
        "name": "Price",
        "keywords": [
            "price",
            "cost",
            "how much",
            "ціна",
            "вартість",
            "скільки коштує",
        ],
        "replies": [
            "Hi {name}! The price depends on the task. Please send me the details.",
            "I can estimate it after a short description of what you need.",
            "Please describe the task and I will give you an approximate price.",
        ],
    },
    {
        "name": "Busy",
        "keywords": [
            "busy",
            "are you free",
            "зайнятий",
            "зайнята",
            "маєш час",
        ],
        "replies": [
            "Hi {name}, I am busy right now and will reply as soon as I can.",
            "Thanks for your message. I will check it a bit later.",
        ],
    },
    {
        "name": "Meeting",
        "keywords": ["meeting", "call", "zoom", "meet", "зустріч", "дзвінок"],
        "replies": [
            "Sure, send me a few time options and I will confirm what works.",
            "I can discuss it on a short call. What time is convenient for you?",
        ],
    },
]


async def seed_demo_rules(session: AsyncSession, owner_user_id: int) -> list[Rule]:
    repo = RuleRepository(session)
    existing_names = {rule.name.casefold() for rule in await repo.list_for_owner(owner_user_id)}
    created: list[Rule] = []
    for rule_data in DEMO_RULES:
        if rule_data["name"].casefold() in existing_names:
            continue
        created.append(
            await repo.create(
                owner_user_id=owner_user_id,
                name=rule_data["name"],
                keywords=rule_data["keywords"],
                replies=rule_data["replies"],
            )
        )
    return created
