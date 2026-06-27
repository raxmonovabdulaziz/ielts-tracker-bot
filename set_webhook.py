# -*- coding: utf-8 -*-
"""
set_webhook.py
Botni deploy qilgandan KEYIN, shu skriptni BIR MARTA o'zingizning
kompyuteringizda ishga tushiring - bu Telegram'ga "botga kelgan xabarlarni
shu manzilga yubor" deb aytadi.

Ishlatish:
    python set_webhook.py <BOT_TOKEN> <RENDER_URL>

Masalan:
    python set_webhook.py 123456:ABC-token https://ielts-bot.onrender.com
"""

import sys
import requests

def main():
    if len(sys.argv) != 3:
        print("Foydalanish: python set_webhook.py <BOT_TOKEN> <RENDER_URL>")
        sys.exit(1)

    token = sys.argv[1]
    base_url = sys.argv[2].rstrip("/")
    webhook_url = f"{base_url}/webhook"

    resp = requests.post(
        f"https://api.telegram.org/bot{token}/setWebhook",
        json={"url": webhook_url},
    )
    print(resp.status_code, resp.json())

if __name__ == "__main__":
    main()
