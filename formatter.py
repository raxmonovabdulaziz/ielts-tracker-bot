# -*- coding: utf-8 -*-
"""
formatter.py
analyzer.compare() natijasini odam o'qiy oladigan o'zbekcha xabarga aylantiradi.
"""

from analyzer import percent_change

LABELS = {
    "reading_count": "📖 Reading",
    "listening_count": "🎧 Listening",
    "writing_count": "✍️ Writing",
    "podcast_minutes": "🎙 Podcast (daqiqa)",
    "speaking_minutes": "🗣 Speaking (daqiqa)",
    "vocab_words": "📝 Yodlangan so'zlar",
    "active_days": "📅 Faol kunlar",
    "total_posts": "✅ Jami postlar",
}


def _fmt_pct(pct):
    if pct is None:
        return "(yangi boshlangan)"
    arrow = "🔺" if pct > 0 else ("🔻" if pct < 0 else "➖")
    return f"{arrow} {abs(pct):.0f}%"


def format_comparison(curr, prev, curr_label, prev_label) -> str:
    lines = [f"📊 *{curr_label}* vs *{prev_label}*", ""]
    for key, title in LABELS.items():
        c = curr[key]
        p = prev[key]
        diff, pct = percent_change(c, p)
        sign = "+" if diff > 0 else ("" if diff == 0 else "")
        lines.append(f"{title}: {c} (avvalgisi: {p})  {sign}{diff:g}  {_fmt_pct(pct)}")
    return "\n".join(lines)


def format_today_summary(records, target_date) -> str:
    todays = [r for r in records if r["date"] == target_date]
    if not todays:
        return f"{target_date.strftime('%d.%m.%Y')} kuni hech narsa topilmadi."
    lines = [f"🗓 {target_date.strftime('%d.%m.%Y')} kuni:"]
    for r in todays:
        day_tag = f" (#day{r['day_number']})" if r["day_number"] else ""
        lines.append(f"\n*Post{day_tag}:*")
        if r["reading_done"]:
            lines.append(f"📖 Reading: {', '.join(r['reading_status']) or 'qilingan'}")
        if r["listening_done"]:
            lines.append(f"🎧 Listening: {', '.join(r['listening_status']) or 'qilingan'}")
        if r["writing_done"]:
            lines.append(f"✍️ Writing: {', '.join(r['writing_status']) or 'qilingan'}")
        if r["podcast_done"]:
            lines.append(f"🎙 Podcast: {r['podcast_minutes']} daqiqa")
        if r["speaking_done"]:
            lines.append(f"🗣 Speaking: {r['speaking_minutes']} daqiqa")
        if r["vocab_done"]:
            lines.append(f"📝 Vocab: {r['vocab_words']} so'z")
    return "\n".join(lines)


HELP_TEXT = (
    "🤖 *IELTS Tracker Bot*\n\n"
    "Buyruqlar:\n"
    "/bugun - bugungi mashg'ulotlar\n"
    "/hafta - shu hafta vs o'tgan hafta\n"
    "/oy - shu oy vs o'tgan oy\n"
    "/yil - shu yil vs o'tgan yil\n"
    "/yangilash - kanalni qaytadan to'liq skanerlash (agar son noto'g'ri ko'rinsa)\n"
)
