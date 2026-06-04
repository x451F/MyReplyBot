from __future__ import annotations

from collections import defaultdict


class TemplateRenderer:
    def render(
        self,
        template: str,
        *,
        sender_name: str | None,
        message_text: str | None,
        rule_name: str | None,
    ) -> str:
        values = defaultdict(
            str,
            {
                "name": sender_name or "",
                "message": message_text or "",
                "rule": rule_name or "",
            },
        )
        try:
            return template.format_map(values)
        except Exception:
            return template
