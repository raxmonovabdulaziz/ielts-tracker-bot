# IELTS Tracker Bot — to'liq bepul, o'zi ishlaydigan bot

Bu bot @until_7 kanalingizdagi har kunlik postlarni o'zi o'qib, haftalik/oylik/
yillik solishtirma tahlil chiqarib beradi. Hech qanday to'lov, hech qanday
server xarajati yo'q.

Quyidagi qadamlarning HAMMASI faqat bir martalik sozlash. Tugagandan keyin
bot doim avtomatik ishlayveradi, siz hech narsa qilmaysiz.

---

## 1-QADAM: Botni @BotFather orqali yaratish (2 daqiqa)

1. Telegram'da **@BotFather** ni qidirib toping va ochib, `/start` bosing.
2. `/newbot` buyrug'ini yuboring.
3. Botga ism bering (masalan: `Until7 Tracker`).
4. Botga username bering — oxiri `bot` bilan tugashi kerak (masalan: `until7_tracker_bot`).
5. BotFather sizga shunga o'xshash **token** yuboradi:
   ```
   123456789:AAExampleTokenDoNotShareThis
   ```
   **Bu tokenni hech kimga bermang va saqlab qo'ying** — keyingi qadamda kerak bo'ladi.

6. Botni kanalingizga **admin** qilib qo'shing:
   - Kanalingizga kiring → "..." (ko'proq) → Administrators → Add Administrator
   - Yangi yaratgan botingizni qidirib, qo'shing (faqat "Post Messages" huquqi kifoya).
   - *(Eslatma: kanal ochiq/public bo'lgani uchun bot postlarni o'qishi uchun
   bu shart emas, lekin kelajakda kerak bo'lib qolishi mumkin, shu uchun qo'shib qo'yamiz.)*

---

## 2-QADAM: Kodni GitHub'ga yuklash (5 daqiqa, akkaunt kerak bo'lsa bepul ochiladi)

1. https://github.com ga kiring, akkauntingiz bo'lmasa **Sign up** orqali bepul oching.
2. Yangi repository yarating: yuqori o'ngdagi **+** belgisi → **New repository**.
   - Repository name: `ielts-tracker-bot`
   - **Public** qilib qoldiring (Render bepul tarifi uchun qulay)
   - **Create repository** bosing.
3. Ochilgan sahifada **"uploading an existing file"** havolasini bosing.
4. Men bergan barcha fayllarni (`app.py`, `parser.py`, `scraper.py`, `analyzer.py`,
   `formatter.py`, `set_webhook.py`, `requirements.txt`) shu yerga sudrab tashlang
   (drag & drop) yoki "choose your files" orqali tanlang.
5. Pastdagi **Commit changes** tugmasini bosing.

---

## 3-QADAM: Render.com'da bepul serverga joylash (5 daqiqa)

1. https://render.com ga kiring, **GitHub orqali** ro'yxatdan o'ting (bepul).
2. Dashboard'da **New +** → **Web Service** ni bosing.
3. GitHub repolaringiz ro'yxatidan `ielts-tracker-bot` ni tanlang → **Connect**.
4. Quyidagi maydonlarni to'ldiring:
   - **Name:** `ielts-tracker-bot` (ixtiyoriy nom)
   - **Region:** eng yaqinini tanlang
   - **Branch:** `main`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Instance Type:** **Free** ni tanlang
5. Pastroqda **Environment Variables** bo'limini topib, qo'shing:
   | Key | Value |
   |---|---|
   | `BOT_TOKEN` | 1-qadamda olgan tokeningiz |
   | `CHANNEL_USERNAME` | `until_7` |
6. **Create Web Service** ni bosing. 2-3 daqiqa kutib turing — Render avtomatik
   build qilib, ishga tushiradi.
7. Tugagach, yuqorida shunga o'xshash manzil chiqadi:
   ```
   https://ielts-tracker-bot.onrender.com
   ```
   Shu manzilni nusxalab oling — keyingi qadamda kerak bo'ladi.

> **Eslatma:** Bepul tarif 15 daqiqa ishlatilmasa "uxlab qoladi" va keyingi
> buyruqqa ~20-30 soniya kechikib javob beradi (birinchi marta). Bu normal va
> shaxsiy bot uchun hech qanday muammo emas.

---

## 4-QADAM: Webhook'ni ulash (1 marta, o'z kompyuteringizda)

Bu — Telegram'ga "botga yozilgan xabarlarni shu Render manziliga yubor" deyish.

1. O'z kompyuteringizda terminal/cmd oching.
2. Quyidagini yozing (o'z token va Render manzilingiz bilan):
   ```
   pip install requests
   python set_webhook.py 123456789:AAExampleTokenDoNotShareThis https://ielts-tracker-bot.onrender.com
   ```
3. `{"ok": true, ...}` chiqsa — tayyor! Bot ishga tushdi.

*(Agar kompyuterda Python o'rnatish qiyin bo'lsa, menga ayting — shu so'rovni
brauzerdan ham yuborish mumkin, faqat manzilni to'g'ri yozish kerak bo'ladi.)*

---

## 5-QADAM: Botni sinab ko'rish

Telegram'da o'z botingizni topib, quyidagi buyruqlarni yuboring:

- `/yordam` — barcha buyruqlar ro'yxati
- `/yangilash` — kanalni to'liq qaytadan skanerlaydi (birinchi marta shuni bosing)
- `/bugun` — bugungi mashg'ulotlar
- `/hafta` — shu hafta vs o'tgan hafta (son va foiz farqi bilan)
- `/oy` — shu oy vs o'tgan oy
- `/yil` — shu yil vs o'tgan yil

---

## Aniqlik haqida (juda muhim)

Bot postlaringizni quyidagi kalit so'zlar orqali tushunadi:
**Reading, Listening, Writing, Speaking, Podcast, Vocab/Lug'at/So'z**.

- **Reading / Listening / Writing** — "Full" yoki "Part-1", "Section-2" kabi
  so'zlarni qatorda qidiradi.
- **Podcast / Speaking** — qatordagi raqam + birlik (`30daqiqa`, `1-hour`,
  `45 min`, `1 soat`) ni daqiqaga o'giradi.
- **Vocab** — raqam + `so'z`/`words` (masalan `20 so'z`) ni qidiradi.

➡️ **Eng aniq natija olish uchun**, iloji bo'lsa, har doim raqam + birlik
yozing: masalan `Podcast 45 daqiqa`, `Speaking 1 soat`, `Vocab 15 so'z`.
Raqamsiz yozsangiz ham bot "qilingan/qilinmagan" deb hisoblayveradi, faqat
daqiqa/so'z soni hisobiga kirmaydi.

Agar keyinchalik formatni o'zgartirsangiz yoki bot biror narsani noto'g'ri
tushunsa — menga aytsangiz, `parser.py` faylini darrov tuzataman.
