# 📘 English Quest Bot — To'liq Arxitektura Hujjati

> **Stek:** Python 3.11+ · aiogram 3.x · SQLite (aiosqlite / SQLAlchemy) · APScheduler · Redis (ixtiyoriy, FSM storage uchun)
> **Turi:** Gamifikatsiyalashgan ingliz tili o'rganish boti (Duolingo-uslub quest tizimi)

---

## 1. Loyiha g'oyasi

Foydalanuvchi botga kirib, "sarguzasht" (quest) formatida ingliz tilini o'rganadi: darslar → mashqlar → testlar → XP → level up → yutuqlar (achievements) → reyting. Bot nafaqat statik darslar beradi, balki **o'yin mexanikasi** orqali foydalanuvchini har kuni qaytib kelishga undaydi (streak, kunlik topshiriq, eslatmalar, do'stlar bilan raqobat).

---

## 2. Texnologik stek

| Qatlam | Texnologiya | Izoh |
|---|---|---|
| Bot framework | **aiogram 3.x** | Router, FSM, Middleware, Filters |
| Baza | **SQLite** + `aiosqlite` yoki `SQLAlchemy (async)` + `alembic` | Migratsiyalar uchun alembic tavsiya etiladi |
| FSM Storage | `MemoryStorage` (dev) → `RedisStorage` (prod) | Ko'p foydalanuvchida Redis shart |
| Scheduler | `APScheduler` | Eslatmalar, kunlik reset, streak tekshiruvi |
| Audio/TTS | `gTTS` / `edge-tts` | Talaffuz mashqlari uchun |
| Sertifikat | `reportlab` yoki `Pillow` | PDF/rasm sertifikat generatsiyasi |
| Grafik/statistika | `matplotlib` yoki `Pillow` | Progress grafiklari |
| To'lov | `Payme / Click / Telegram Payments API` | Premium podписка uchun |
| Logging | `loguru` | Fayl + konsol logging |
| Konfiguratsiya | `pydantic-settings` + `.env` | Muhit o'zgaruvchilari |
| Deploy | `Docker` + `docker-compose` | systemd yoki polling/webhook |
| Test | `pytest` + `pytest-asyncio` | Unit va integration testlar |

---

## 3. Loyiha papka strukturasi

```
english_quest_bot/
├── bot.py                      # Entry point (dispatcher, router ulash)
├── config.py                   # Sozlamalar (pydantic-settings)
├── .env
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
│
├── database/
│   ├── models.py                # SQLAlchemy modellari yoki dataclasslar
│   ├── engine.py                 # DB connection/session
│   ├── requests/                 # CRUD funksiyalar (repository pattern)
│   │   ├── user_repo.py
│   │   ├── lesson_repo.py
│   │   ├── quiz_repo.py
│   │   ├── quest_repo.py
│   │   ├── achievement_repo.py
│   │   └── stats_repo.py
│   └── migrations/               # Alembic migratsiyalari
│
├── handlers/
│   ├── user/
│   │   ├── start.py               # /start, ro'yxatdan o'tish, til tanlash
│   │   ├── placement_test.py      # Daraja aniqlash testi
│   │   ├── main_menu.py
│   │   ├── lessons.py             # Darslar
│   │   ├── vocabulary.py          # Lug'at/flashcard
│   │   ├── grammar.py             # Grammatika mashqlari
│   │   ├── quiz.py                # Test/quiz tizimi
│   │   ├── quests.py              # Quest (bosqichma-bosqich topshiriqlar)
│   │   ├── speaking.py            # Talaffuz/audio mashqlari
│   │   ├── minigames.py           # So'z topish, hangman va h.k.
│   │   ├── profile.py             # Profil, statistika
│   │   ├── leaderboard.py         # Reyting jadvali
│   │   ├── referral.py            # Do'st taklif qilish
│   │   ├── achievements.py        # Yutuqlar/nishonlar
│   │   ├── daily_tasks.py         # Kunlik/haftalik topshiriqlar
│   │   ├── streak.py              # Streak tizimi
│   │   ├── premium.py             # Premium/to'lov
│   │   ├── settings.py            # Til, bildirishnoma sozlamalari
│   │   ├── certificate.py         # Sertifikat olish
│   │   └── support.py             # Feedback/yordam
│   │
│   └── admin/
│       ├── admin_panel.py         # Asosiy admin menyu
│       ├── content_manager.py     # Dars/quiz/quest qo'shish-o'chirish
│       ├── broadcast.py           # Xabar/reklama yuborish
│       ├── user_manager.py        # Foydalanuvchini bloklash, ban
│       └── analytics.py           # Statistika, grafiklar
│
├── keyboards/
│   ├── inline.py
│   └── reply.py
│
├── states/
│   ├── registration.py
│   ├── quiz_states.py
│   ├── quest_states.py
│   └── admin_states.py
│
├── middlewares/
│   ├── throttling.py              # Anti-spam / flood control
│   ├── db_middleware.py           # DB session inject qilish
│   ├── logging_middleware.py
│   ├── ban_check_middleware.py
│   └── i18n_middleware.py         # Ko'p tillilik
│
├── services/
│   ├── xp_service.py              # XP hisoblash, level up logikasi
│   ├── streak_service.py
│   ├── achievement_service.py
│   ├── tts_service.py             # Audio generatsiya
│   ├── certificate_service.py
│   ├── payment_service.py
│   └── scheduler_service.py       # APScheduler joblar
│
├── utils/
│   ├── logger.py
│   ├── validators.py
│   └── helpers.py
│
├── locales/                       # i18n fayllar (uz.json, ru.json, en.json)
│
└── tests/
    ├── test_handlers.py
    └── test_services.py
```

---

## 4. Ma'lumotlar bazasi arxitekturasi (SQLite)

### 4.1 `users`
| Field | Type | Izoh |
|---|---|---|
| id | INTEGER PK | |
| telegram_id | BIGINT UNIQUE | |
| full_name | TEXT | |
| username | TEXT | |
| interface_lang | TEXT | uz/ru/en |
| level | TEXT | A1–C2 (CEFR) |
| xp | INTEGER DEFAULT 0 | |
| coins | INTEGER DEFAULT 0 | ichki valyuta (do'kon uchun) |
| streak_count | INTEGER DEFAULT 0 | |
| last_active_date | DATE | streak hisoblash uchun |
| is_premium | BOOLEAN DEFAULT 0 | |
| premium_until | DATETIME NULL | |
| referral_id | INTEGER NULL | kim taklif qilgan |
| is_banned | BOOLEAN DEFAULT 0 | |
| created_at | DATETIME | |

### 4.2 `lessons`
| Field | Type |
|---|---|
| id | INTEGER PK |
| title | TEXT |
| level | TEXT (A1-C2) |
| content | TEXT |
| order_index | INTEGER |
| xp_reward | INTEGER |

### 4.3 `vocabulary`
word_id, word, translation, example_sentence, level, topic, audio_url

### 4.4 `quizzes` / `quiz_questions` / `quiz_answers`
- `quizzes`: id, lesson_id, title, level
- `quiz_questions`: id, quiz_id, question_text, question_type (single/multiple/audio/typing)
- `quiz_answers`: id, question_id, answer_text, is_correct

### 4.5 `quests`
id, title, description, required_level, xp_reward, coin_reward, steps_count, is_active

### 4.6 `quest_steps`
id, quest_id, step_order, step_type (lesson/quiz/vocab/speaking), reference_id

### 4.7 `user_progress`
id, user_id, lesson_id/quest_id, status (started/completed), score, completed_at

### 4.8 `achievements`
id, title, description, icon, condition_type (streak_7, level_up, xp_1000...), condition_value

### 4.9 `user_achievements`
id, user_id, achievement_id, unlocked_at

### 4.10 `daily_tasks`
id, task_type, description, xp_reward, date

### 4.11 `user_daily_tasks`
id, user_id, task_id, is_completed, completed_at

### 4.12 `leaderboard_cache` (ixtiyoriy, tezkorlik uchun)
user_id, weekly_xp, monthly_xp, rank

### 4.13 `referrals`
id, inviter_id, invited_id, bonus_given

### 4.14 `payments`
id, user_id, amount, provider, status, created_at

### 4.15 `feedback`
id, user_id, message, status, created_at

### 4.16 `logs` (ixtiyoriy, DB-based audit)
id, user_id, action, timestamp

---

## 5. FUNKSIYALAR RO'YXATI (30 ta)

### 🟢 A. Ro'yxatdan o'tish va profil
1. **/start va onboarding** — ism, interfeys tili tanlash
2. **Placement test** — foydalanuvchi darajasini (A1–C2) aniqlaydigan kirish testi
3. **Profil sahifasi** — level, XP, streak, coin, statistika ko'rinishi
4. **Sozlamalar** — til, bildirishnoma vaqti, ovoz on/off

### 🟢 B. Ta'lim mazmuni
5. **Darslar tizimi** — daraja bo'yicha strukturalangan darslar
6. **Lug'at/flashcard mashqlari** — spaced repetition (SM-2 algoritmi) bilan
7. **Grammatika mashqlari** — tanlab javob berish, bo'sh joy to'ldirish
8. **Talaffuz/audio mashqlari** — TTS orqali eshitib takrorlash, voice-message qabul qilish
9. **Tinglab tushunish (listening)** — audio + savol-javob
10. **Kunlik so'z (word of the day)** — har kuni yangi so'z push qilish

### 🟢 C. Test va baholash
11. **Quiz tizimi** — bir nechta savol turlari (single/multi/matching/typing)
12. **Darajani oshirish testi (level-up exam)**
13. **Xatolar tahlili** — foydalanuvchi ko'p xato qilgan mavzularni ko'rsatish

### 🟢 D. Gamifikatsiya
14. **XP va level tizimi** — har topshiriq uchun ochko
15. **Streak (kunlik faollik ketma-ketligi)** — streak buzilganda eslatma
16. **Coin/ichki valyuta va do'kon** — coin evaziga bonus darslar, avatar va h.k.
17. **Achievements/nishonlar** — masalan "7 kunlik streak", "100 so'z yodladi"
18. **Quest tizimi** — bosqichma-bosqich topshiriqlar zanjiri (hikoya asosida)
19. **Mini-o'yinlar** — hangman, so'z topish, memory-match

### 🟢 E. Ijtimoiy funksiyalar
20. **Reyting jadvali (leaderboard)** — haftalik/oylik/umumiy
21. **Do'stlar bilan challenge** — 1v1 tezkor viktorina
22. **Referral tizimi** — do'st taklif qilib bonus olish

### 🟢 F. Eslatma va davomiylik
23. **Push-eslatmalar** — APScheduler orqali "darsni unutmang" xabari
24. **Kunlik/haftalik topshiriqlar (daily quests)**

### 🟢 G. Yutuq va tan olinish
25. **PDF sertifikat generatsiyasi** — darajani tugatgach avtomatik yuboriladi
26. **Progress grafigi** — haftalik XP grafik ko'rinishida (matplotlib/Pillow)

### 🟢 H. Monetizatsiya
27. **Premium podписка** — reklamasiz, qo'shimcha darslar, cheksiz jon (hearts)
28. **To'lov integratsiyasi** — Payme/Click/Telegram Stars

### 🟢 I. Admin va boshqaruv
29. **Admin panel** — statistika, foydalanuvchi boshqaruvi, broadcast xabar
30. **Kontent boshqaruvi (CMS)** — admin darslar/quiz/quest qo'shishi, botni qayta ishga tushirmasdan

### 🟢 J. Qo'shimcha (bonus takliflar)
31. **Ko'p tillilik (i18n)** — interfeys uz/ru/en tillarida
32. **Feedback/support** — foydalanuvchidan xabar qabul qilish, admin javob berishi
33. **"Hearts" (jon) tizimi** — Duolingo uslubida xato qilganda jon kamayadi
34. **AI orqali erkin matn tekshirish** (ixtiyoriy, OpenAI/Claude API) — insho yozish mashqi
35. **Backup tizimi** — SQLite bazani avtomatik zaxiralash (cron)

---

## 6. FSM (Holatlar mashinasi) tuzilishi

```python
class Registration(StatesGroup):
    choosing_language = State()
    entering_name = State()
    placement_test = State()

class QuizStates(StatesGroup):
    in_progress = State()
    waiting_answer = State()

class QuestStates(StatesGroup):
    active_quest = State()
    in_step = State()

class SpeakingStates(StatesGroup):
    waiting_voice = State()

class AdminStates(StatesGroup):
    broadcast_message = State()
    add_lesson = State()
    add_quiz_question = State()
```

Har bir handler tegishli `Router()` ichida joylashadi, `bot.py` da barcha routerlar `dp.include_router()` orqali ulanadi.

---

## 7. Gamifikatsiya mexanikasi (logika)

- **XP formula:** `level_xp_required = base_xp * (level ^ 1.5)`
- **Streak:** har kuni kamida 1 dars/quiz tugatilsa `streak_count += 1`, aks holda `APScheduler` orqali kechqurun tekshirilib, 0 ga tushiriladi (24 soat grace period bilan).
- **Hearts (jon):** noto'g'ri javobda -1, premium foydalanuvchida cheksiz, oddiy foydalanuvchida 5 tadan, 4 soatda 1 ta tiklanadi.
- **Achievement trigger:** har amal (dars tugatish, streak, XP) dan so'ng `achievement_service.check_conditions(user_id)` chaqiriladi.

---

## 8. Middleware qatlami

| Middleware | Vazifa |
|---|---|
| `ThrottlingMiddleware` | Spam/flood himoyasi |
| `DbSessionMiddleware` | Har handlerga DB session inject qilish |
| `BanCheckMiddleware` | Bloklangan foydalanuvchini to'xtatish |
| `I18nMiddleware` | Til bo'yicha matnlarni almashtirish |
| `LoggingMiddleware` | Har action logga yozish |

---

## 9. Xavfsizlik va barqarorlik

- `.env` orqali maxfiy tokenlar (BOT_TOKEN, ADMIN_IDS, DB_PATH)
- SQL-injection oldini olish uchun faqat parametrlashtirilgan so'rovlar
- Har bir og'ir operatsiya (broadcast, statistika) — `asyncio.Semaphore` bilan cheklanadi
- Xatoliklarni ushlash uchun global `error_handler` (aiogram `@router.errors()`)
- Loglar `loguru` orqali kunlik rotatsiya bilan saqlanadi
- SQLite `WAL mode` yoqiladi (concurrent yozish uchun)

---

## 10. Deployment

```yaml
# docker-compose.yml (qisqartirilgan)
services:
  bot:
    build: .
    restart: always
    env_file: .env
    volumes:
      - ./data:/app/data   # SQLite fayl shu yerda saqlanadi
  redis:
    image: redis:alpine
```

- **Polling** — kichik/o'rta loyihalar uchun yetarli
- **Webhook** — yuqori yuklama bo'lsa (Nginx + SSL orqali)
- Bazani muntazam zaxiralash uchun cron job: `sqlite3 data/bot.db ".backup data/backup_$(date +%F).db"`

---

## 11. Kengaytirish yo'nalishlari (Roadmap)

- Web dashboard (FastAPI + admin panel UI)
- Multiplayer real-time viktorina (WebSocket)
- Sun'iy intellekt suhbat-partner (speaking practice uchun AI chatbot)
- Ota-ona/o'qituvchi uchun monitoring paneli
- Mobil ilova bilan sinxronizatsiya (agar kelajakda kerak bo'lsa)

---

## 12. Ishga tushirish tartibi (qisqacha)

1. `pip install -r requirements.txt`
2. `.env` faylni to'ldirish (`BOT_TOKEN`, `ADMIN_IDS`)
3. `alembic upgrade head` — bazani yaratish
4. `python bot.py` — botni ishga tushirish

---

**Xulosa:** Ushbu arxitektura 30+ funksiyani, to'liq gamifikatsiya tizimini, admin CMS panelini va kengaytiriladigan modulli tuzilmani o'z ichiga oladi. Har bir modul alohida fayl/paket sifatida ajratilgan bo'lib, jamoa bo'lib ishlashga va kelajakda yangi funksiyalar qo'shishga qulay.