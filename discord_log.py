import os
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

COLORS = {
    "moedas": 0xF5A623,
    "super": 0xFFD700,
    "relampago": 0xFF4500,
    "carrinho": 0x00AFF0,
    "promo": 0x7289DA,
}

ICONS = {
    "moedas": "🪙",
    "super": "⭐️",
    "relampago": "⚡️",
    "carrinho": "🔗",
    "promo": "🎁",
}


def log_link(command: str, user: str, original_url: str, generated_links: list[str]) -> None:
    if not WEBHOOK_URL:
        return

    icon = ICONS.get(command, "🔗")
    color = COLORS.get(command, 0x7289DA)
    timestamp = datetime.now(timezone.utc).isoformat()

    links_value = "\n".join(generated_links)

    embed = {
        "title": f"{icon} Link gerado — /{command}",
        "color": color,
        "fields": [
            {"name": "Usuário", "value": user, "inline": True},
            {"name": "Comando", "value": f"/{command}", "inline": True},
            {"name": "Link Original", "value": original_url, "inline": False},
            {"name": "Link(s) Gerado(s)", "value": links_value, "inline": False},
        ],
        "timestamp": timestamp,
        "footer": {"text": "DescontosdoRyu Bot"},
    }

    try:
        requests.post(WEBHOOK_URL, json={"embeds": [embed]}, timeout=5)
    except Exception:
        pass
