# -*- coding: utf-8 -*-
"""
app.py
Telegram bot uchun webhook serveri (Flask).
Render.com kabi bepul xostingda ishlaydi.

Kerakli muhit o'zgaruvchilari (Environment Variables):
  BOT_TOKEN          - @BotFather'dan olingan token
  CHANNEL_USERNAME   - kanal username, masalan: until_7  (https://t.me/until_7)
  WEBHOOK_SECRET     - (ixtiyoriy) Telegram webhook xavfsizlik tokeni
"""

import os
import time
import logging
from datetime import date

import requests
from flask import Flask, request, jsonify

from scraper import fetch_all_messages
from analyzer import compare
from formatter import format_comparison, format_today_summary, HELP_TEXT

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("ielts-bot")

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "until_7")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Oddiy xotiradagi keshe - har safar kanalni to'liq qaytadan o'qimaslik uchun
_cache = {"records": None, "fetched_at": 0}
CACHE_TTL_SECONDS = 120  # 2 daqiqa


def get_records(force: bool = False):
    now = time.time()
    if force or _cache["records"] is None or (now - _cache["fetched_at"] > CACHE_TTL_SECONDS):
        log.info("Kanal qayta skanerlanmoqda: %s", CHANNEL_USERNAME)
        _cache["records"] = fetch_all_messages(CHANNEL_USERNAME)
        _cache["fetched_at"] = now
    return _cache["records"]


def send_message(chat_id, text):
    try:
        requests.post(
            f"{TELEGRAM_API}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "Markdown",
            },
            timeout=15,
        )
    except Exception as e:
        log.exception("sendMessage xato: %s", e)


@app.route("/", methods=["GET"])
def index():
    return "IELTS Tracker Bot ishlayapti ✅"


@app.route("/webhook", methods=["POST"])
def webhook():
    if WEBHOOK_SECRET:
        token_header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if token_header != WEBHOOK_SECRET:
            return jsonify({"ok": False}), 403

    update = request.get_json(silent=True) or {}
    message = update.get("message") or update.get("channel_post")
    if not message:
        return jsonify({"ok": True})

    chat_id = message["chat"]["id"]
    text = (message.get("text") or "").strip()

    try:
        handle_command(chat_id, text)
    except Exception as e:
        log.exception("Buyruqni bajarishda xato: %s", e)
        send_message(chat_id, f"⚠️ Xatolik yuz berdi: {e}")

    return jsonify({"ok": True})


def handle_command(chat_id, text):
    cmd = text.lower().split()[0] if text else ""

    if cmd in ("/start", "/yordam", "/help"):
        send_message(chat_id, HELP_TEXT)
        return

    if cmd == "/yangilash":
        send_message(chat_id, "🔄 Kanal to'liq qayta skanerlanmoqda, biroz kuting...")
        records = get_records(force=True)
        send_message(chat_id, f"✅ Yangilandi. Jami {len(records)} post topildi.")
        return

    if cmd == "/bugun":
        records = get_records()
        send_message(chat_id, format_today_summary(records, date.today()))
        return

    if cmd == "/hafta":
        records = get_records()
        curr, prev, cl, pl = compare(records, "week")
        send_message(chat_id, format_comparison(curr, prev, cl, pl))
        return

    if cmd == "/oy":
        records = get_records()
        curr, prev, cl, pl = compare(records, "month")
        send_message(chat_id, format_comparison(curr, prev, cl, pl))
        return

    if cmd == "/yil":
        records = get_records()
        curr, prev, cl, pl = compare(records, "year")
        send_message(chat_id, format_comparison(curr, prev, cl, pl))
        return

    send_message(chat_id, "Buyruqni tushunmadim. /yordam yozing.")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
