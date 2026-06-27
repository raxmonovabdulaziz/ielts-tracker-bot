# -*- coding: utf-8 -*-
"""
scraper.py
Ochiq (public) Telegram kanalining t.me/s/<username> sahifasini o'qib,
barcha postlarni (sahifalab, "before=" orqali orqaga qaytib) yig'ib oladi.

DIQQAT: Bu usul faqat ochiq/public kanallar uchun ishlaydi va Bot Token
talab qilmaydi - chunki t.me/s/ sahifasi har kimga ochiq.
"""

import re
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

from parser import parse_message

TASHKENT = ZoneInfo("Asia/Tashkent")
BASE_URL = "https://t.me/s/{channel}"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}


def _fetch_page(channel: str, before: int | None = None) -> str:
    url = BASE_URL.format(channel=channel)
    params = {}
    if before:
        params["before"] = before
    resp = requests.get(url, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp.text


def _parse_page(html: str):
    """Bir sahifadagi barcha postlarni (xom holatda) qaytaradi."""
    soup = BeautifulSoup(html, "html.parser")
    messages = []
    for wrap in soup.select("div.tgme_widget_message"):
        msg_id = wrap.get("data-post", "").split("/")[-1]
        if not msg_id.isdigit():
            continue
        msg_id = int(msg_id)

        text_div = wrap.select_one(".tgme_widget_message_text")
        text = text_div.get_text(separator="\n").strip() if text_div else ""

        time_tag = wrap.select_one("time")
        if not time_tag or not time_tag.get("datetime"):
            continue
        dt_raw = time_tag["datetime"]
        dt = datetime.fromisoformat(dt_raw).astimezone(TASHKENT)

        messages.append((msg_id, text, dt))
    return messages


def fetch_all_messages(channel: str, max_pages: int = 60, pause: float = 0.4):
    """
    Kanaldagi BARCHA xabarlarni eskidan-yangiga qarab tartiblangan holda qaytaradi.
    max_pages - xavfsizlik chegarasi (har sahifa ~20 xabar, 60 sahifa ~1200 xabar).
    """
    all_msgs = {}
    before = None
    pages = 0

    while pages < max_pages:
        html = _fetch_page(channel, before)
        page_msgs = _parse_page(html)
        if not page_msgs:
            break

        new_count = 0
        for msg_id, text, dt in page_msgs:
            if msg_id not in all_msgs:
                all_msgs[msg_id] = (text, dt)
                new_count += 1

        oldest_id = min(m[0] for m in page_msgs)
        if before is not None and oldest_id >= before:
            break  # ortga siljimadi -> oxiriga yetdik
        before = oldest_id

        pages += 1
        if new_count == 0:
            break
        time.sleep(pause)

    records = []
    for msg_id, (text, dt) in all_msgs.items():
        records.append(parse_message(text, msg_id, dt))

    records.sort(key=lambda r: r["datetime"])
    return records


def fetch_recent_messages(channel: str, pages: int = 4, pause: float = 0.4):
    """Faqat so'nggi N sahifani o'qiydi (tezroq, /hafta va /oy buyruqlari uchun yetarli)."""
    return fetch_all_messages(channel, max_pages=pages, pause=pause)
