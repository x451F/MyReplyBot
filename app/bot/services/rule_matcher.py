from __future__ import annotations

from dataclasses import dataclass

from app.bot.db.models import Rule


@dataclass(frozen=True)
class RuleMatch:
    rule: Rule
    keyword: str


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    return " ".join(value.casefold().strip().split())


def parse_keywords(raw: str) -> list[str]:
    seen: set[str] = set()
    keywords: list[str] = []
    for item in raw.split(","):
        keyword = " ".join(item.strip().split())
        normalized = normalize_text(keyword)
        if keyword and normalized not in seen:
            keywords.append(keyword)
            seen.add(normalized)
    return keywords


def parse_replies(raw: str) -> list[str]:
    return [line.strip() for line in raw.splitlines() if line.strip()]


class RuleMatcher:
    def match(self, text: str | None, rules: list[Rule]) -> RuleMatch | None:
        normalized_text = normalize_text(text)
        if not normalized_text:
            return None

        for rule in rules:
            if not rule.is_active:
                continue
            for keyword in rule.keywords:
                normalized_keyword = normalize_text(keyword)
                if normalized_keyword and normalized_keyword in normalized_text:
                    return RuleMatch(rule=rule, keyword=keyword)
        return None
