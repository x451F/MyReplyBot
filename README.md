# Private Reply Rules Assistant

Telegram bot MVP for Telegram Business/Profile automation. It helps an account owner respond faster to incoming private messages by matching deterministic keyword rules and showing prepared reply buttons.

## Architecture Plan

The bot is intentionally rules-based and owner-controlled:

- `handlers/` receives Telegram updates and keeps Telegram UX code thin.
- `services/` contains deterministic matching, cooldown checks, and template rendering.
- `db/` contains async SQLAlchemy models and repositories.
- `PendingReply` stores the full private-message context needed for a later button click, while callback data only contains short IDs.
- Rules can run in suggest-only mode or auto-reply mode. Auto-reply sends the first reply option automatically.

When a `business_message` arrives, the bot finds the saved business connection, checks whether the owner is paused, matches active rules, enforces cooldown, creates a pending reply, and sends a control card to the owner. When the owner taps a reply button, the bot sends the selected text back to the original private chat with `business_connection_id`.

Tie-breaking for multiple matched rules: higher numeric `priority` wins. If priorities are equal, the most recently updated rule wins.

## Features

- Telegram Business/Profile automation updates:
  - `business_connection`
  - `business_message`
- Owner rule management:
  - `/start`
  - `/help`
  - `/rules`
  - `/language`
  - `/privacy`
  - `/pause`
  - `/resume`
  - `/seed_demo_rules`
  - `/cancel`
- Rule operations:
  - Add rule
  - List rules
  - View rule
  - Enable or disable rule
  - Delete rule
  - Edit keywords
  - Edit reply options
  - Edit cooldown
  - Switch between suggest-only and auto-reply mode
- Unicode keyword matching with Ukrainian and English support.
- Localized owner UI in English, Ukrainian, and French.
- Per-rule, per-incoming-chat cooldown. Default: 30 minutes.
- Safe reply placeholders:
  - `{name}` - sender display name
  - `{message}` - original message text
  - `{rule}` - triggered rule name

## Demo Rules

Price:

- Keywords: `price`, `cost`, `how much`, `ціна`, `вартість`, `скільки коштує`
- Replies:
  - `Hi {name}! The price depends on the task. Please send me the details.`
  - `I can estimate it after a short description of what you need.`
  - `Please describe the task and I will give you an approximate price.`

Busy:

- Keywords: `busy`, `are you free`, `зайнятий`, `зайнята`, `маєш час`
- Replies:
  - `Hi {name}, I am busy right now and will reply as soon as I can.`
  - `Thanks for your message. I will check it a bit later.`

Meeting:

- Keywords: `meeting`, `call`, `zoom`, `meet`, `зустріч`, `дзвінок`
- Replies:
  - `Sure, send me a few time options and I will confirm what works.`
  - `I can discuss it on a short call. What time is convenient for you?`

You can create these examples with `/seed_demo_rules`.

## Create a Bot

1. Open Telegram and start [BotFather](https://t.me/BotFather).
2. Run `/newbot`.
3. Choose a bot name and username.
4. Copy the bot token into `.env`.

Telegram Business/Profile automation setup depends on Telegram rollout and client version. In Telegram settings, look for a Business, Telegram Business, Profile automation, or Chatbots section, then connect your bot to the account. Exact menu names can vary.

Useful references:

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [aiogram documentation](https://docs.aiogram.dev/)

## Install Locally

Python 3.12+ is required.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
BOT_TOKEN=123456:your-token
DATABASE_URL=sqlite+aiosqlite:///./data/bot.db
LOG_LEVEL=INFO
```

Run:

```bash
python -m app.bot.main
```

The app creates the `data/` directory if it is missing.

## Docker

```bash
cp .env.example .env
docker build -t private-reply-rules-assistant .
docker run --rm --env-file .env -v "$PWD/data:/app/data" private-reply-rules-assistant
```

## Basic Test Flow

1. Start the bot with `/start` from the owner Telegram account.
2. Optional: run `/language` and choose English, Ukrainian, or French.
3. Run `/seed_demo_rules`.
4. Open `/rules` and review the created rules.
5. Connect the bot in Telegram Business/Profile automation settings.
6. From another Telegram account, send the owner a private message such as `Hi, how much does it cost?`
7. The owner should receive a control message in the bot chat with reply buttons.
8. Tap a reply button.
9. The bot sends that selected reply into the original private chat using `business_connection_id`.

## Privacy Behavior

This bot handles private messages, so it keeps logging conservative:

- Full incoming private message texts are not logged at INFO level.
- Stored owner data: Telegram user ID, first name, username, language, pause status.
- Stored business data: business connection ID, owner user ID, owner bot-chat ID if available, enabled status, rights if Telegram provides them.
- Stored rule data: names, keywords, reply templates, status, priority, cooldown.
- Stored pending reply data: original private chat ID, original message ID, business connection ID, incoming text, sender display name, reply options snapshot, status.
- Stored cooldown data: owner ID, rule ID, original chat ID, business connection ID, timestamp.

Use `/pause` to stop creating suggestions. Use `/resume` to turn processing back on.

## Current Limitations

- The bot works with Telegram Business/Profile automation updates, not normal userbot access.
- It cannot read all Telegram chats unless the owner grants access through Telegram settings.
- It cannot intercept a message before the owner sends it.
- The MVP handles text messages only.
- Auto-reply mode is available, but new rules should use it only when the first reply option is safe to send automatically.
- Exact BotFather and Telegram Business menu names may vary depending on Telegram rollout.
- SQLite startup table creation is used instead of Alembic migrations for MVP simplicity.

## Development Notes

Code entrypoint:

```bash
python -m app.bot.main
```

Syntax check:

```bash
python -m compileall app
```

The project is structured so future AI features can be added without changing the handler shape:

- AI keyword suggestions can live beside `services/rule_matcher.py`.
- AI reply improvement can extend `services/template_renderer.py` or a new reply service.
- AI intent detection can run before deterministic rule fallback.
- AI regenerate can create new `PendingReply.reply_options` snapshots and use a new callback prefix.
