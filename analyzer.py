# -*- coding: utf-8 -*-
"""
analyzer.py
parser.py orqali olingan "record" larni vaqt bo'yicha guruhlab,
joriy va o'tgan davr orasidagi son va foiz farqini hisoblaydi.
"""

from datetime import date, timedelta


METRIC_KEYS = [
    "reading_count",
    "listening_count",
    "writing_count",
    "podcast_minutes",
    "speaking_minutes",
    "vocab_words",
    "active_days",
    "total_posts",
]


def _empty_totals():
    return {k: 0 for k in METRIC_KEYS}


def _add_record(totals: dict, rec: dict):
    totals["total_posts"] += 1
    if rec["reading_done"]:
        totals["reading_count"] += 1
    if rec["listening_done"]:
        totals["listening_count"] += 1
    if rec["writing_done"]:
        totals["writing_count"] += 1
    totals["podcast_minutes"] += rec["podcast_minutes"]
    totals["speaking_minutes"] += rec["speaking_minutes"]
    totals["vocab_words"] += rec["vocab_words"]


def summarize(records: list, start: date, end: date) -> dict:
    """[start, end) oraliqidagi (end kiritilmaydi) barcha postlarni jamlaydi."""
    totals = _empty_totals()
    days_seen = set()
    for rec in records:
        d = rec["date"]
        if start <= d < end:
            _add_record(totals, rec)
            days_seen.add(d)
    totals["active_days"] = len(days_seen)
    return totals


def percent_change(curr: float, prev: float):
    """(farq, foiz) qaytaradi. prev=0 bo'lsa foiz None (cheksizlik)."""
    diff = curr - prev
    if prev == 0:
        return diff, None
    pct = (diff / prev) * 100
    return diff, pct


def compare(records: list, period: str, reference: date | None = None):
    """
    period: "week" | "month" | "year"
    reference: solishtirish qaysi sanaga nisbatan (default: bugun)
    Qaytaradi: (curr_totals, prev_totals, curr_label, prev_label)
    """
    ref = reference or date.today()

    if period == "week":
        weekday = ref.weekday()  # 0=Dushanba
        curr_start = ref - timedelta(days=weekday)
        curr_end = curr_start + timedelta(days=7)
        prev_start = curr_start - timedelta(days=7)
        prev_end = curr_start
        curr_label = f"{curr_start.strftime('%d.%m')} - {ref.strftime('%d.%m')} (shu hafta)"
        prev_label = f"{prev_start.strftime('%d.%m')} - {(prev_end - timedelta(days=1)).strftime('%d.%m')} (o'tgan hafta)"

    elif period == "month":
        curr_start = ref.replace(day=1)
        if curr_start.month == 12:
            curr_end = curr_start.replace(year=curr_start.year + 1, month=1)
        else:
            curr_end = curr_start.replace(month=curr_start.month + 1)
        if curr_start.month == 1:
            prev_start = curr_start.replace(year=curr_start.year - 1, month=12)
        else:
            prev_start = curr_start.replace(month=curr_start.month - 1)
        prev_end = curr_start
        curr_label = curr_start.strftime("%Y-%m (shu oy)")
        prev_label = prev_start.strftime("%Y-%m (o'tgan oy)")

    elif period == "year":
        curr_start = ref.replace(month=1, day=1)
        curr_end = curr_start.replace(year=curr_start.year + 1)
        prev_start = curr_start.replace(year=curr_start.year - 1)
        prev_end = curr_start
        curr_label = f"{curr_start.year} (shu yil)"
        prev_label = f"{prev_start.year} (o'tgan yil)"

    else:
        raise ValueError("period 'week', 'month' yoki 'year' bo'lishi kerak")

    curr_totals = summarize(records, curr_start, curr_end)
    prev_totals = summarize(records, prev_start, prev_end)
    return curr_totals, prev_totals, curr_label, prev_label
