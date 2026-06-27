# -*- coding: utf-8 -*-
"""
parser.py
Bitta kanal postining matnini (masalan: "Reading Full + analysis\nFull podcast\n#day159")
tuzilgan lug'atga (dict) o'giradi.

Bu modul botning "miyasi" - agar siz yangi yozish uslubini qo'shsangiz
(masalan yangi mashg'ulot turi), shu yerga yangi regex qo'shiladi.
"""

import re

DAY_RE = re.compile(r"#day(\d+)", re.IGNORECASE)

# vaqt birliklarini daqiqaga o'girish: soat/hour -> *60, daqiqa/min -> *1
TIME_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*-?\s*(soat|hour|hr|daqiqa|daqiqalik|minut|min)\b",
    re.IGNORECASE,
)

# so'zlab yozilgan vaqtlar uchun zaxira (ba'zan raqamsiz yoziladi)
WORD_TIME_MAP = {
    "one hour": 60,
    "bir soat": 60,
    "half hour": 30,
    "yarim soat": 30,
}

WORD_COUNT_RE = re.compile(
    r"(\d+)\s*(?:ta\s*)?(?:so['’`]?z|soz|words?)\b", re.IGNORECASE
)

STATUS_RE = re.compile(
    r"\b(full|part[-\s]?\d+(?:[-\s]?\d+)?|section[-\s]?\d+(?:[-\s]?\d+)?)\b",
    re.IGNORECASE,
)

SKILL_KEYWORDS = {
    "reading": ["reading", "o'qish"],
    "listening": ["listening", "tinglash"],
    "writing": ["writing", "yozish", "essay"],
}

QUANT_KEYWORDS = {
    "podcast": ["podcast"],
    "speaking": ["speaking", "gapirish"],
    "vocab": ["vocab", "lug'at", "lugat", "so'z", "word"],
}


def _line_minutes(line: str) -> int:
    """Bir qatordan vaqtni daqiqada qaytaradi (topilmasa 0)."""
    total = 0
    for amount, unit in TIME_RE.findall(line):
        amount = float(amount.replace(",", "."))
        unit = unit.lower()
        if unit in ("soat", "hour", "hr"):
            total += amount * 60
        else:
            total += amount
    if total == 0:
        low = line.lower()
        for phrase, minutes in WORD_TIME_MAP.items():
            if phrase in low:
                total += minutes
    return int(round(total))


def _line_word_count(line: str) -> int:
    nums = WORD_COUNT_RE.findall(line)
    return sum(int(n) for n in nums) if nums else 0


def _line_status(line: str):
    m = STATUS_RE.search(line)
    if m:
        return m.group(1).strip().title()
    return None


def parse_message(text: str, msg_id: int, dt) -> dict:
    """
    text   - postning matni (Telegram'dagi <br> larni \n ga aylantirilgan holda)
    msg_id - Telegram message id (https://t.me/kanal/<msg_id>)
    dt     - datetime obyekti (timezone bilan, Asia/Tashkent ga keltirilgan)
    """
    record = {
        "msg_id": msg_id,
        "datetime": dt,
        "date": dt.date(),
        "day_number": None,
        "raw_text": text,
        "reading_done": False,
        "reading_status": [],
        "listening_done": False,
        "listening_status": [],
        "writing_done": False,
        "writing_status": [],
        "podcast_done": False,
        "podcast_minutes": 0,
        "speaking_done": False,
        "speaking_minutes": 0,
        "vocab_done": False,
        "vocab_words": 0,
        "has_analysis": "analysis" in text.lower() or "tahlil" in text.lower(),
    }

    day_match = DAY_RE.search(text)
    if day_match:
        record["day_number"] = int(day_match.group(1))

    lines = [l for l in text.split("\n") if l.strip()]

    for line in lines:
        low = line.lower()

        # Avval "vocab/podcast/speaking" qatorlarini aniqlaymiz - agar shu
        # so'zlar bo'lsa, qator ASOSAN ular haqida deb hisoblanadi (masalan
        # "Vocab ...from analysis of Listening" - bu Listening EMAS, Vocab).
        is_vocab_line = any(k in low for k in QUANT_KEYWORDS["vocab"])
        is_podcast_line = any(k in low for k in QUANT_KEYWORDS["podcast"])
        is_speaking_line = any(k in low for k in QUANT_KEYWORDS["speaking"])

        if is_vocab_line:
            record["vocab_done"] = True
            record["vocab_words"] += _line_word_count(line)
        if is_podcast_line:
            record["podcast_done"] = True
            record["podcast_minutes"] += _line_minutes(line)
        if is_speaking_line:
            record["speaking_done"] = True
            record["speaking_minutes"] += _line_minutes(line)

        if is_vocab_line or is_podcast_line or is_speaking_line:
            continue  # bu qator allaqachon hisoblandi

        for skill, keywords in SKILL_KEYWORDS.items():
            if any(k in low for k in keywords):
                record[f"{skill}_done"] = True
                status = _line_status(line)
                record[f"{skill}_status"].append(status or line.strip())

    return record
