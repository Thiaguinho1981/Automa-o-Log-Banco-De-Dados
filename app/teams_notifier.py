import logging

import requests
from app.config import TEAMS_WEBHOOK_URL


def enviar_teams(mensagem: str) -> bool:

    if not TEAMS_WEBHOOK_URL:
        print("Teams nao configurado.")
        return False

    payload = {
        "type": "message",
        "attachments": [
            {
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": {
                    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                    "type": "AdaptiveCard",
                    "version": "1.4",
                    "body": [
                        {
                            "type": "TextBlock",
                            "text": mensagem,
                            "wrap": True,
                            "size": "Medium"
                        }
                    ]
                }
            }
        ]
    }

    try:

        response = requests.post(
            TEAMS_WEBHOOK_URL,
            json=payload,
            timeout=15
        )

        response.raise_for_status()

        print("Mensagem enviada para o Teams.")
        return True

    except Exception as erro:

        print(f"Erro ao enviar Teams: {erro}")
        return False
