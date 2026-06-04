from __future__ import annotations

SUPPORTED_LANGUAGES = ("en", "uk", "fr")
DEFAULT_LANGUAGE = "en"


def normalize_language_code(language_code: str | None) -> str:
    if not language_code:
        return DEFAULT_LANGUAGE
    normalized = language_code.casefold().split("-", maxsplit=1)[0].split("_", maxsplit=1)[0]
    return normalized if normalized in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "btn_rules": "Rules",
        "btn_add_rule": "Add rule",
        "btn_pause": "Pause",
        "btn_resume": "Resume",
        "btn_help": "Help",
        "btn_privacy": "Privacy",
        "btn_language": "Language",
        "menu_placeholder": "Manage reply rules",
        "inline_add_rule": "Add rule",
        "inline_list_rules": "List rules",
        "inline_disable": "Disable",
        "inline_enable": "Enable",
        "inline_edit_keywords": "Edit keywords",
        "inline_edit_replies": "Edit replies",
        "inline_delete": "Delete",
        "inline_back_to_list": "Back to list",
        "inline_suggest_only": "Suggest only",
        "inline_auto_disabled": "Auto-send (disabled in MVP)",
        "inline_ignore": "Ignore",
        "inline_send": "Send {number}: {preview}",
        "start": (
            "Private Reply Rules Assistant\n\n"
            "This bot helps you respond faster to private Telegram messages connected through "
            "Telegram Business/Profile automation.\n\n"
            "You create simple rules with keywords and prepared replies. When someone writes a "
            "matching private message, I show you reply buttons. You choose what to send.\n\n"
            "The MVP does not auto-send replies by default."
        ),
        "help": (
            "Commands:\n"
            "/rules - manage trigger rules\n"
            "/language - change language\n"
            "/pause - stop processing business messages\n"
            "/resume - start processing business messages again\n"
            "/privacy - see what data is stored\n"
            "/seed_demo_rules - add example rules\n"
            "/cancel - cancel the current flow\n\n"
            "Connect the bot in Telegram Business/Profile automation settings, then create rules. "
            "When a private incoming message matches a rule, you will receive one-tap "
            "reply options."
        ),
        "privacy": (
            "Privacy summary:\n"
            "- I store your Telegram user ID, business connection ID, rules, and cooldown logs.\n"
            "- For pending suggestions, I store the original text, sender display name, chat ID, "
            "and reply options so your button click can send the correct reply.\n"
            "- I do not log full private message texts at INFO level.\n"
            "- Use /pause to stop processing business messages. Use /resume to enable it again."
        ),
        "paused": "Paused. Matching private business messages will not create suggestions.",
        "resumed": "Resumed. Matching private business messages can create suggestions again.",
        "demo_exists": "Demo rules already exist.",
        "demo_created": "Created {count} demo rules. Open /rules to review them.",
        "choose_language": "Choose language:",
        "language_updated": "Language updated.",
        "no_rules": "You do not have rules yet. Add your first rule.",
        "rules_title": "Your rules:",
        "rule_status_on": "on",
        "rule_status_off": "off",
        "rule_list_item": "#{id} [{status}] {name} - {count} keywords",
        "rule_status_active": "active",
        "rule_status_disabled": "disabled",
        "rule_detail": (
            "Rule #{id}: {name}\n"
            "Status: {status}\n"
            "Mode: {mode}\n"
            "Priority: {priority}\n"
            "Cooldown: {cooldown_minutes} min\n\n"
            "Keywords:\n{keywords}\n\n"
            "Replies:\n{replies}"
        ),
        "cancelled": "Cancelled.",
        "ask_rule_name": "Rule name? Example: Price",
        "empty_rule_name": "Please send a rule name.",
        "ask_keywords": (
            "Send keywords separated by commas.\n"
            "Example: price, cost, how much, ціна"
        ),
        "empty_keywords": "Please send at least one keyword.",
        "ask_replies": (
            "Send reply options, one per line.\n\n"
            "Example:\n"
            "Hi {name}, please send me the details.\n"
            "I can estimate it after a short description."
        ),
        "empty_replies": "Please send at least one reply option.",
        "choose_mode": "Choose rule mode:",
        "saved_rule": "Saved rule.",
        "auto_note": "Auto-send is disabled in this MVP, so the rule was saved as suggest-only.",
        "rule_not_found": "Rule not found.",
        "deleted": "Deleted.",
        "ask_new_keywords": "Send new keywords separated by commas.",
        "keywords_updated": "Keywords updated.",
        "ask_new_replies": "Send new reply options, one per line.",
        "replies_updated": "Replies updated.",
        "suggestion_card": (
            "Triggered rule: {rule}\n"
            "Sender: {sender}\n\n"
            "Original message:\n{message}\n\n"
            "Choose a reply:"
        ),
        "unknown_sender": "Unknown",
        "invalid_button": "Invalid button.",
        "suggestion_not_found": "Suggestion not found.",
        "already_status": "Already {status}.",
        "reply_option_not_found": "Reply option not found.",
        "telegram_send_failed_alert": "Telegram could not send this reply.",
        "send_failed": (
            "Failed to send reply.\n\n"
            "Telegram error: {error}\n"
            "The business connection may be disabled or no longer allowed to reply."
        ),
        "sent_reply": "Sent reply:\n\n{reply}",
        "sent_alert": "Sent.",
        "ignored": "Ignored suggestion.",
        "ignored_alert": "Ignored.",
    },
    "uk": {
        "btn_rules": "Правила",
        "btn_add_rule": "Додати правило",
        "btn_pause": "Пауза",
        "btn_resume": "Відновити",
        "btn_help": "Допомога",
        "btn_privacy": "Приватність",
        "btn_language": "Мова",
        "menu_placeholder": "Керування правилами відповідей",
        "inline_add_rule": "Додати правило",
        "inline_list_rules": "Список правил",
        "inline_disable": "Вимкнути",
        "inline_enable": "Увімкнути",
        "inline_edit_keywords": "Змінити ключові слова",
        "inline_edit_replies": "Змінити відповіді",
        "inline_delete": "Видалити",
        "inline_back_to_list": "Назад до списку",
        "inline_suggest_only": "Тільки пропонувати",
        "inline_auto_disabled": "Автовідповідь (вимкнено в MVP)",
        "inline_ignore": "Ігнорувати",
        "inline_send": "Надіслати {number}: {preview}",
        "start": (
            "Private Reply Rules Assistant\n\n"
            "Цей бот допомагає швидше відповідати на приватні повідомлення "
            "Telegram, "
            "підключені через Telegram Business/Profile automation.\n\n"
            "Ви створюєте прості правила з ключовими словами та готовими "
            "відповідями. "
            "Коли хтось пише повідомлення, яке підходить під правило, бот "
            "показує кнопки відповідей. Ви самі обираєте, що надіслати.\n\n"
            "У MVP бот не надсилає відповіді автоматично за замовчуванням."
        ),
        "help": (
            "Команди:\n"
            "/rules - керувати правилами\n"
            "/language - змінити мову\n"
            "/pause - зупинити обробку business-повідомлень\n"
            "/resume - знову увімкнути обробку business-повідомлень\n"
            "/privacy - подивитися, які дані зберігаються\n"
            "/seed_demo_rules - додати приклади правил\n"
            "/cancel - скасувати поточну дію\n\n"
            "Підключіть бота в налаштуваннях Telegram Business/Profile "
            "automation, "
            "потім створіть правила. Коли приватне повідомлення збігається "
            "з правилом, "
            "ви отримаєте кнопки для відповіді в один дотик."
        ),
        "privacy": (
            "Приватність:\n"
            "- Я зберігаю ваш Telegram ID, business connection ID, правила "
            "та журнали cooldown.\n"
            "- Для очікуваних підказок зберігаються оригінальний текст, "
            "ім'я відправника, ID чату та варіанти відповідей, щоб кнопка "
            "могла надіслати правильну відповідь.\n"
            "- Повні тексти приватних повідомлень не пишуться в INFO-логи.\n"
            "- Використайте /pause, щоб зупинити обробку. /resume увімкне "
            "її знову."
        ),
        "paused": (
            "Пауза увімкнена. Business-повідомлення не створюватимуть "
            "підказки."
        ),
        "resumed": (
            "Обробку відновлено. Business-повідомлення знову можуть "
            "створювати підказки."
        ),
        "demo_exists": "Демо-правила вже існують.",
        "demo_created": (
            "Створено демо-правил: {count}. Відкрийте /rules, щоб "
            "переглянути їх."
        ),
        "choose_language": "Оберіть мову:",
        "language_updated": "Мову оновлено.",
        "no_rules": "У вас ще немає правил. Додайте перше правило.",
        "rules_title": "Ваші правила:",
        "rule_status_on": "увімкнено",
        "rule_status_off": "вимкнено",
        "rule_list_item": "#{id} [{status}] {name} - ключових слів: {count}",
        "rule_status_active": "активне",
        "rule_status_disabled": "вимкнене",
        "rule_detail": (
            "Правило #{id}: {name}\n"
            "Статус: {status}\n"
            "Режим: {mode}\n"
            "Пріоритет: {priority}\n"
            "Cooldown: {cooldown_minutes} хв\n\n"
            "Ключові слова:\n{keywords}\n\n"
            "Відповіді:\n{replies}"
        ),
        "cancelled": "Скасовано.",
        "ask_rule_name": "Назва правила? Наприклад: Ціна",
        "empty_rule_name": "Будь ласка, надішліть назву правила.",
        "ask_keywords": (
            "Надішліть ключові слова через кому.\n"
            "Приклад: ціна, вартість, скільки коштує"
        ),
        "empty_keywords": "Надішліть хоча б одне ключове слово.",
        "ask_replies": (
            "Надішліть варіанти відповідей, кожен з нового рядка.\n\n"
            "Приклад:\n"
            "Привіт, {name}, надішліть, будь ласка, деталі.\n"
            "Я зможу оцінити після короткого опису."
        ),
        "empty_replies": "Надішліть хоча б один варіант відповіді.",
        "choose_mode": "Оберіть режим правила:",
        "saved_rule": "Правило збережено.",
        "auto_note": (
            "Автовідповідь вимкнена в цьому MVP, тому правило збережено "
            "як suggest-only."
        ),
        "rule_not_found": "Правило не знайдено.",
        "deleted": "Видалено.",
        "ask_new_keywords": "Надішліть нові ключові слова через кому.",
        "keywords_updated": "Ключові слова оновлено.",
        "ask_new_replies": (
            "Надішліть нові варіанти відповідей, кожен з нового рядка."
        ),
        "replies_updated": "Відповіді оновлено.",
        "suggestion_card": (
            "Спрацювало правило: {rule}\n"
            "Відправник: {sender}\n\n"
            "Оригінальне повідомлення:\n{message}\n\n"
            "Оберіть відповідь:"
        ),
        "unknown_sender": "Невідомо",
        "invalid_button": "Некоректна кнопка.",
        "suggestion_not_found": "Підказку не знайдено.",
        "already_status": "Вже має статус: {status}.",
        "reply_option_not_found": "Варіант відповіді не знайдено.",
        "telegram_send_failed_alert": (
            "Telegram не зміг надіслати цю відповідь."
        ),
        "send_failed": (
            "Не вдалося надіслати відповідь.\n\n"
            "Помилка Telegram: {error}\n"
            "Business connection може бути вимкнено або більше не мати "
            "права відповідати."
        ),
        "sent_reply": "Надіслана відповідь:\n\n{reply}",
        "sent_alert": "Надіслано.",
        "ignored": "Підказку проігноровано.",
        "ignored_alert": "Проігноровано.",
    },
    "fr": {
        "btn_rules": "Règles",
        "btn_add_rule": "Ajouter une règle",
        "btn_pause": "Pause",
        "btn_resume": "Reprendre",
        "btn_help": "Aide",
        "btn_privacy": "Confidentialité",
        "btn_language": "Langue",
        "menu_placeholder": "Gérer les règles de réponse",
        "inline_add_rule": "Ajouter une règle",
        "inline_list_rules": "Liste des règles",
        "inline_disable": "Désactiver",
        "inline_enable": "Activer",
        "inline_edit_keywords": "Modifier les mots-clés",
        "inline_edit_replies": "Modifier les réponses",
        "inline_delete": "Supprimer",
        "inline_back_to_list": "Retour à la liste",
        "inline_suggest_only": "Suggestion seulement",
        "inline_auto_disabled": "Envoi auto (désactivé dans le MVP)",
        "inline_ignore": "Ignorer",
        "inline_send": "Envoyer {number}: {preview}",
        "start": (
            "Private Reply Rules Assistant\n\n"
            "Ce bot vous aide à répondre plus vite aux messages privés Telegram connectés via "
            "Telegram Business/Profile automation.\n\n"
            "Vous créez des règles simples avec des mots-clés et des réponses préparées. "
            "Quand un message privé correspond à une règle, le bot vous montre des boutons "
            "de réponse. Vous choisissez ce qui doit être envoyé.\n\n"
            "Le MVP n'envoie pas de réponses automatiquement par défaut."
        ),
        "help": (
            "Commandes:\n"
            "/rules - gérer les règles\n"
            "/language - changer la langue\n"
            "/pause - arrêter le traitement des messages business\n"
            "/resume - reprendre le traitement des messages business\n"
            "/privacy - voir les données stockées\n"
            "/seed_demo_rules - ajouter des règles d'exemple\n"
            "/cancel - annuler l'action en cours\n\n"
            "Connectez le bot dans les réglages Telegram Business/Profile automation, puis "
            "créez des règles. Quand un message privé correspond à une règle, vous recevez "
            "des boutons de réponse en un clic."
        ),
        "privacy": (
            "Confidentialité:\n"
            "- Je stocke votre ID Telegram, le business connection ID, les règles et les logs "
            "de cooldown.\n"
            "- Pour les suggestions en attente, je stocke le texte original, le nom affiché "
            "de l'expéditeur, l'ID du chat et les options de réponse afin que le bouton "
            "envoie la bonne réponse.\n"
            "- Les textes complets des messages privés ne sont pas écrits dans les logs INFO.\n"
            "- Utilisez /pause pour arrêter le traitement. /resume le réactive."
        ),
        "paused": "Pause activée. Les messages business privés ne créeront pas de suggestions.",
        "resumed": (
            "Traitement repris. Les messages business privés peuvent créer "
            "des suggestions."
        ),
        "demo_exists": "Les règles de démonstration existent déjà.",
        "demo_created": (
            "{count} règles de démonstration créées. Ouvrez /rules pour "
            "les consulter."
        ),
        "choose_language": "Choisissez la langue:",
        "language_updated": "Langue mise à jour.",
        "no_rules": "Vous n'avez pas encore de règles. Ajoutez votre première règle.",
        "rules_title": "Vos règles:",
        "rule_status_on": "actif",
        "rule_status_off": "inactif",
        "rule_list_item": "#{id} [{status}] {name} - {count} mots-clés",
        "rule_status_active": "active",
        "rule_status_disabled": "désactivée",
        "rule_detail": (
            "Règle #{id}: {name}\n"
            "Statut: {status}\n"
            "Mode: {mode}\n"
            "Priorité: {priority}\n"
            "Cooldown: {cooldown_minutes} min\n\n"
            "Mots-clés:\n{keywords}\n\n"
            "Réponses:\n{replies}"
        ),
        "cancelled": "Annulé.",
        "ask_rule_name": "Nom de la règle? Exemple: Prix",
        "empty_rule_name": "Veuillez envoyer un nom de règle.",
        "ask_keywords": (
            "Envoyez les mots-clés séparés par des virgules.\n"
            "Exemple: prix, coût, combien"
        ),
        "empty_keywords": "Veuillez envoyer au moins un mot-clé.",
        "ask_replies": (
            "Envoyez les réponses possibles, une par ligne.\n\n"
            "Exemple:\n"
            "Bonjour {name}, envoyez-moi les détails s'il vous plaît.\n"
            "Je pourrai faire une estimation après une courte description."
        ),
        "empty_replies": "Veuillez envoyer au moins une réponse.",
        "choose_mode": "Choisissez le mode de la règle:",
        "saved_rule": "Règle enregistrée.",
        "auto_note": (
            "L'envoi automatique est désactivé dans ce MVP; la règle a été "
            "enregistrée en suggestion seulement."
        ),
        "rule_not_found": "Règle introuvable.",
        "deleted": "Supprimé.",
        "ask_new_keywords": "Envoyez les nouveaux mots-clés séparés par des virgules.",
        "keywords_updated": "Mots-clés mis à jour.",
        "ask_new_replies": "Envoyez les nouvelles réponses, une par ligne.",
        "replies_updated": "Réponses mises à jour.",
        "suggestion_card": (
            "Règle déclenchée: {rule}\n"
            "Expéditeur: {sender}\n\n"
            "Message original:\n{message}\n\n"
            "Choisissez une réponse:"
        ),
        "unknown_sender": "Inconnu",
        "invalid_button": "Bouton invalide.",
        "suggestion_not_found": "Suggestion introuvable.",
        "already_status": "Déjà {status}.",
        "reply_option_not_found": "Option de réponse introuvable.",
        "telegram_send_failed_alert": "Telegram n'a pas pu envoyer cette réponse.",
        "send_failed": (
            "Impossible d'envoyer la réponse.\n\n"
            "Erreur Telegram: {error}\n"
            "La business connection peut être désactivée ou ne plus autoriser les réponses."
        ),
        "sent_reply": "Réponse envoyée:\n\n{reply}",
        "sent_alert": "Envoyé.",
        "ignored": "Suggestion ignorée.",
        "ignored_alert": "Ignoré.",
    },
}


class _SafeFormatDict(dict[str, object]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def t(language_code: str | None, key: str, **kwargs: object) -> str:
    language = normalize_language_code(language_code)
    template = MESSAGES.get(language, MESSAGES[DEFAULT_LANGUAGE]).get(
        key,
        MESSAGES[DEFAULT_LANGUAGE][key],
    )
    return template.format_map(_SafeFormatDict(kwargs))


def texts_for_key(key: str) -> set[str]:
    return {messages[key] for messages in MESSAGES.values()}
