from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.db.models import Rule
from app.bot.db.repositories import RuleRepository
from app.bot.i18n import normalize_language_code


DEMO_RULES = {
    "en": [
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
    ],
    "uk": [
        {
            "name": "Ціна",
            "keywords": [
                "ціна",
                "вартість",
                "скільки коштує",
                "price",
                "cost",
                "how much",
            ],
            "replies": [
                (
                    "Привіт, {name}! Ціна залежить від задачі. Надішліть, "
                    "будь ласка, деталі."
                ),
                (
                    "Я зможу оцінити після короткого опису того, що вам "
                    "потрібно."
                ),
                "Опишіть задачу, і я дам орієнтовну вартість.",
            ],
        },
        {
            "name": "Зайнятий",
            "keywords": [
                "зайнятий",
                "зайнята",
                "маєш час",
                "busy",
                "are you free",
            ],
            "replies": [
                (
                    "Привіт, {name}, зараз я зайнятий і відповім, щойно "
                    "зможу."
                ),
                "Дякую за повідомлення. Я перегляну його трохи пізніше.",
            ],
        },
        {
            "name": "Зустріч",
            "keywords": [
                "зустріч",
                "дзвінок",
                "meeting",
                "call",
                "zoom",
            ],
            "replies": [
                (
                    "Так, надішліть кілька варіантів часу, і я підтверджу, "
                    "що підходить."
                ),
                (
                    "Можемо обговорити це на короткому дзвінку. Коли вам "
                    "зручно?"
                ),
            ],
        },
    ],
    "fr": [
        {
            "name": "Prix",
            "keywords": [
                "prix",
                "coût",
                "combien",
                "combien ça coûte",
                "price",
                "cost",
            ],
            "replies": [
                "Bonjour {name}! Le prix dépend de la tâche. Envoyez-moi les détails.",
                "Je pourrai faire une estimation après une courte description de votre besoin.",
                "Décrivez la tâche et je vous donnerai un prix approximatif.",
            ],
        },
        {
            "name": "Occupé",
            "keywords": [
                "occupé",
                "occupée",
                "disponible",
                "busy",
                "are you free",
            ],
            "replies": [
                (
                    "Bonjour {name}, je suis occupé pour le moment et je "
                    "répondrai dès que possible."
                ),
                "Merci pour votre message. Je le regarderai un peu plus tard.",
            ],
        },
        {
            "name": "Réunion",
            "keywords": [
                "réunion",
                "appel",
                "visio",
                "meeting",
                "call",
                "zoom",
            ],
            "replies": [
                "Bien sûr, envoyez-moi quelques créneaux et je confirmerai ce qui convient.",
                "Nous pouvons en discuter lors d'un court appel. Quel horaire vous convient?",
            ],
        },
    ],
}


async def seed_demo_rules(
    session: AsyncSession,
    owner_user_id: int,
    language_code: str | None = None,
) -> list[Rule]:
    repo = RuleRepository(session)
    existing_names = {rule.name.casefold() for rule in await repo.list_for_owner(owner_user_id)}
    created: list[Rule] = []
    for rule_data in DEMO_RULES[normalize_language_code(language_code)]:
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
