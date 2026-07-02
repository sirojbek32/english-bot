"""
Barcha darajalar uchun darslar, quizlar va questlar seed qilish.
Mavjud ma'lumotlar saqlanadi — faqat yo'q bo'lgan level ma'lumotlari qo'shiladi.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import Lesson, Quiz, QuizQuestion, QuizAnswer, Quest, QuestStep, Achievement
from utils.logger import logger


# ──────────────────────────────────────────────
#  BARCHA DARAJA UCHUN MA'LUMOTLAR
# ──────────────────────────────────────────────

SEED_DATA = {
    "A1": {
        "lessons": [
            {
                "title": "To Be (Am / Is / Are)",
                "order_index": 1,
                "xp_reward": 20,
                "content": (
                    "🟢 <b>A1 — To Be fe'li</b>\n\n"
                    "'To Be' fe'li ingliz tilidagi eng asosiy fe'l.\n\n"
                    "<b>Hozirgi zamon shakllari:</b>\n"
                    "▸ I <b>am</b> a student.  (Men talabaman)\n"
                    "▸ He / She / It <b>is</b> happy.  (U baxtli)\n"
                    "▸ We / You / They <b>are</b> friends.  (Biz do'stmiz)\n\n"
                    "<b>Inkor shakli:</b>\n"
                    "▸ I am <b>not</b> tired.\n"
                    "▸ She <b>isn't</b> a teacher.\n\n"
                    "<b>Savol shakli:</b>\n"
                    "▸ <b>Are</b> you ready?\n"
                    "▸ <b>Is</b> he your brother?\n\n"
                    "💡 <i>Eslab qoling: I→am, He/She/It→is, qolganlar→are</i>"
                ),
                "quiz": {
                    "title": "To Be Quiz",
                    "questions": [
                        {"text": "They ___ happy today.", "options": ["is", "are", "am", "be"], "correct": 1},
                        {"text": "She ___ a doctor.", "options": ["am", "are", "is", "be"], "correct": 2},
                        {"text": "___ you from Tashkent?", "options": ["Is", "Am", "Are", "Be"], "correct": 2},
                    ]
                }
            },
            {
                "title": "Alphabet & Numbers (1–100)",
                "order_index": 2,
                "xp_reward": 15,
                "content": (
                    "🟢 <b>A1 — Alifbo va Raqamlar</b>\n\n"
                    "<b>Ingliz alifbosi:</b> A B C D E F G H I J K L M N O P Q R S T U V W X Y Z\n\n"
                    "<b>Raqamlar (1–20):</b>\n"
                    "1-one  2-two  3-three  4-four  5-five\n"
                    "6-six  7-seven  8-eight  9-nine  10-ten\n"
                    "11-eleven  12-twelve  13-thirteen  14-fourteen  15-fifteen\n"
                    "16-sixteen  17-seventeen  18-eighteen  19-nineteen  20-twenty\n\n"
                    "<b>O'nliklar:</b>\n"
                    "30-thirty  40-forty  50-fifty  60-sixty\n"
                    "70-seventy  80-eighty  90-ninety  100-one hundred\n\n"
                    "💡 <i>21 = twenty-one, 35 = thirty-five</i>"
                ),
                "quiz": {
                    "title": "Numbers Quiz",
                    "questions": [
                        {"text": "How do you say '15' in English?", "options": ["fifty", "fifteen", "five", "fiveteen"], "correct": 1},
                        {"text": "How do you say '40' in English?", "options": ["fourteen", "forty", "four", "fourty"], "correct": 1},
                        {"text": "What is 'twenty-three' in numbers?", "options": ["32", "23", "13", "2003"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Greetings & Introductions",
                "order_index": 3,
                "xp_reward": 15,
                "content": (
                    "🟢 <b>A1 — Salomlashish va tanishish</b>\n\n"
                    "<b>Salomlashish:</b>\n"
                    "▸ Hello! / Hi! — Salom!\n"
                    "▸ Good morning! — Xayrli tong!\n"
                    "▸ Good afternoon! — Xayrli kun!\n"
                    "▸ Good evening! — Xayrli oqshom!\n\n"
                    "<b>Tanishish:</b>\n"
                    "▸ What is your name? — Ismingiz nima?\n"
                    "▸ My name is ... — Mening ismim ...\n"
                    "▸ Nice to meet you! — Tanishganimdan xursandman!\n"
                    "▸ Where are you from? — Siz qayerdansiz?\n"
                    "▸ I am from Uzbekistan. — Men O'zbekistondan.\n\n"
                    "<b>Xayrlashish:</b>\n"
                    "▸ Goodbye! / Bye! — Xayr!\n"
                    "▸ See you later! — Ko'rishguncha!"
                ),
                "quiz": {
                    "title": "Greetings Quiz",
                    "questions": [
                        {"text": "How do you say 'Xayrli tong' in English?", "options": ["Good night", "Good afternoon", "Good morning", "Hello"], "correct": 2},
                        {"text": "What does 'Nice to meet you' mean?", "options": ["Ko'rishguncha", "Xayr", "Tanishganimdan xursandman", "Qayerdansiz?"], "correct": 2},
                        {"text": "How do you ask someone's name?", "options": ["Where are you?", "What is your name?", "How old are you?", "Are you ok?"], "correct": 1},
                    ]
                }
            },
        ],
        "quest": {
            "title": "🌱 A1: Boshlang'ich Sarguzasht",
            "description": "To Be fe'lini, raqamlarni va salomlashishni o'rgan. Ingliz tili sayohatingiz shu yerdan boshlanadi!",
            "xp_reward": 80,
            "coin_reward": 15,
        }
    },

    "A2": {
        "lessons": [
            {
                "title": "Past Simple (O'tgan zamon)",
                "order_index": 1,
                "xp_reward": 25,
                "content": (
                    "🔵 <b>A2 — Past Simple</b>\n\n"
                    "O'tgan zamondagi tugallangan harakatlar uchun ishlatiladi.\n\n"
                    "<b>To'g'ri fe'llar (Regular verbs):</b>\n"
                    "Fe'l + <b>-ed</b>\n"
                    "▸ play → play<b>ed</b> (o'ynadi)\n"
                    "▸ visit → visit<b>ed</b> (bordi)\n"
                    "▸ work → work<b>ed</b> (ishladi)\n\n"
                    "<b>Noto'g'ri fe'llar (Irregular verbs):</b>\n"
                    "▸ go → <b>went</b>  (bordi)\n"
                    "▸ eat → <b>ate</b>  (yedi)\n"
                    "▸ see → <b>saw</b>  (ko'rdi)\n"
                    "▸ have → <b>had</b>  (edi / bor edi)\n\n"
                    "<b>Inkor:</b> did not (didn't) + V1\n"
                    "▸ I <b>didn't go</b> to school yesterday.\n\n"
                    "<b>Savol:</b> Did + S + V1?\n"
                    "▸ <b>Did</b> she call you?\n\n"
                    "💡 <i>Vaqt iboralari: yesterday, last week, ago, in 2020</i>"
                ),
                "quiz": {
                    "title": "Past Simple Quiz",
                    "questions": [
                        {"text": "She ___ (visit) her grandmother last week.", "options": ["visit", "visits", "visited", "visiting"], "correct": 2},
                        {"text": "We ___ (go) to the park yesterday.", "options": ["go", "goes", "went", "goed"], "correct": 2},
                        {"text": "I ___ not ___ (eat) breakfast this morning.", "options": ["did / ate", "did / eat", "do / eat", "does / eaten"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Present Continuous (Hozirda bo'layotgan harakat)",
                "order_index": 2,
                "xp_reward": 25,
                "content": (
                    "🔵 <b>A2 — Present Continuous</b>\n\n"
                    "Hozirda bajarilayotgan yoki vaqtinchalik harakatlar uchun.\n\n"
                    "<b>Shakli:</b> am/is/are + V-<b>ing</b>\n\n"
                    "<b>Misollar:</b>\n"
                    "▸ I <b>am reading</b> a book now. (O'qiyapman)\n"
                    "▸ She <b>is working</b> from home. (Ishlayapti)\n"
                    "▸ They <b>are playing</b> outside. (O'ynayaptilar)\n\n"
                    "<b>-ing qo'shish qoidalari:</b>\n"
                    "▸ Oddiy: work→work<b>ing</b>\n"
                    "▸ -e bilan tugasa: write→writ<b>ing</b>\n"
                    "▸ Qisqa unli+undosh: run→runn<b>ing</b>\n\n"
                    "<b>Inkor:</b> am/is/are + not + V-ing\n"
                    "▸ He <b>is not sleeping</b>.\n\n"
                    "<b>Savol:</b> Am/Is/Are + S + V-ing?\n"
                    "▸ <b>Are</b> you listening?\n\n"
                    "💡 <i>Vaqt iboralari: now, at the moment, currently, right now</i>"
                ),
                "quiz": {
                    "title": "Present Continuous Quiz",
                    "questions": [
                        {"text": "Look! The cat ___ (sleep) on the sofa.", "options": ["sleep", "slept", "is sleeping", "sleeps"], "correct": 2},
                        {"text": "We ___ (not / watch) TV right now.", "options": ["isn't watching", "are not watching", "were not watching", "don't watching"], "correct": 1},
                        {"text": "___ she ___ (cook) dinner now?", "options": ["Is / cooking", "Does / cook", "Did / cooked", "Are / cook"], "correct": 0},
                    ]
                }
            },
            {
                "title": "Modal Verbs: Can & Must",
                "order_index": 3,
                "xp_reward": 25,
                "content": (
                    "🔵 <b>A2 — Modal Fe'llar: Can & Must</b>\n\n"
                    "<b>CAN</b> — qobiliyat / imkoniyat / ruxsat\n"
                    "▸ I <b>can</b> speak English. (Inglizcha gaplasha olaman)\n"
                    "▸ <b>Can</b> you help me? (Yordam bera olasizmi?)\n"
                    "▸ You <b>can't</b> park here. (Bu yerda to'xtay olmaysiz)\n\n"
                    "<b>MUST</b> — majburiyat / zaruriyat\n"
                    "▸ You <b>must</b> study hard. (Qattiq o'qishingiz shart)\n"
                    "▸ She <b>must not</b> be late. (Kechikmasligi kerak)\n\n"
                    "<b>SHOULD</b> — maslahat berish\n"
                    "▸ You <b>should</b> drink more water. (Ko'proq suv ichishingiz kerak)\n\n"
                    "💡 <i>Modal fe'llardan keyin V1 (infinitiv) keladi: can GO, must EAT</i>"
                ),
                "quiz": {
                    "title": "Modal Verbs Quiz",
                    "questions": [
                        {"text": "She ___ swim very fast. She is a champion!", "options": ["must", "can", "should", "is"], "correct": 1},
                        {"text": "You ___ wear a seatbelt. It's the law.", "options": ["can", "should", "must", "could"], "correct": 2},
                        {"text": "You look tired. You ___ get some rest.", "options": ["must", "can", "should", "will"], "correct": 2},
                    ]
                }
            },
        ],
        "quest": {
            "title": "🔷 A2: Vaqt Sayohatchisi",
            "description": "O'tgan zamon, hozirgi davom va modal fe'llarni egallang. Vaqt orqali sayohat qiling!",
            "xp_reward": 100,
            "coin_reward": 20,
        }
    },

    "B1": {
        "lessons": [
            {
                "title": "Present Perfect (Tajriba va natija)",
                "order_index": 1,
                "xp_reward": 30,
                "content": (
                    "🟡 <b>B1 — Present Perfect</b>\n\n"
                    "Hayotiy tajribani yoki yaqinda bo'lgan va hozir ta'sir ko'rsatuvchi harakatlarni bildiradi.\n\n"
                    "<b>Shakli:</b> have/has + V3 (past participle)\n\n"
                    "<b>Misollar:</b>\n"
                    "▸ I <b>have visited</b> London.  (London ga bordim — tajriba)\n"
                    "▸ She <b>has finished</b> her homework.  (Uy vazifasini bajardi — natija)\n"
                    "▸ They <b>have never seen</b> snow.  (Qorni hech qachon ko'rishmagan)\n\n"
                    "<b>Kalit so'zlar:</b>\n"
                    "▸ ever, never, already, yet, just, since, for\n\n"
                    "<b>Past Simple vs Present Perfect:</b>\n"
                    "▸ I <b>went</b> to Paris in 2019.  ✅ (aniq vaqt)\n"
                    "▸ I <b>have been</b> to Paris.  ✅ (vaqt aytilmagan)\n\n"
                    "💡 <i>V3 irregular: go→gone, eat→eaten, see→seen, write→written</i>"
                ),
                "quiz": {
                    "title": "Present Perfect Quiz",
                    "questions": [
                        {"text": "I ___ (never / try) sushi before.", "options": ["have never tried", "never tried", "had never tried", "never have tried"], "correct": 0},
                        {"text": "She ___ (just / finish) the report.", "options": ["just finished", "has just finished", "just has finished", "finished just"], "correct": 1},
                        {"text": "___ you ever ___ (be) to Japan?", "options": ["Did / go", "Have / been", "Are / going", "Were / been"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Conditional Type 1 & 2 (Shartli gaplar)",
                "order_index": 2,
                "xp_reward": 35,
                "content": (
                    "🟡 <b>B1 — Shartli Gaplar</b>\n\n"
                    "<b>First Conditional (Haqiqiy holat):</b>\n"
                    "If + Present Simple → will + V1\n"
                    "▸ If it <b>rains</b>, I <b>will</b> stay home.\n"
                    "▸ If you <b>study</b>, you <b>will</b> pass the exam.\n\n"
                    "<b>Second Conditional (Xayoliy holat):</b>\n"
                    "If + Past Simple → would + V1\n"
                    "▸ If I <b>had</b> money, I <b>would</b> buy a car.\n"
                    "▸ If she <b>were</b> here, she <b>would</b> help us.\n\n"
                    "<b>Farqi:</b>\n"
                    "▸ 1st: Ehtimol yuz berishi mumkin ✅\n"
                    "▸ 2nd: Hayoliy / hozirda mumkin emas 💭\n\n"
                    "💡 <i>If I were you... — maslahat berishda ko'p ishlatiladi</i>"
                ),
                "quiz": {
                    "title": "Conditionals Quiz",
                    "questions": [
                        {"text": "If it ___ tomorrow, we will cancel the picnic.", "options": ["rained", "rains", "will rain", "rain"], "correct": 1},
                        {"text": "If I ___ enough money, I would buy a new phone.", "options": ["have", "will have", "had", "has"], "correct": 2},
                        {"text": "She would travel the world if she ___ rich.", "options": ["is", "was / were", "will be", "has been"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Passive Voice (Majhul nisbat)",
                "order_index": 3,
                "xp_reward": 35,
                "content": (
                    "🟡 <b>B1 — Majhul Nisbat (Passive Voice)</b>\n\n"
                    "Harakat bajaruvchi emas, harakat ob'ekti muhim bo'lganda ishlatiladi.\n\n"
                    "<b>Shakli:</b> be + V3\n\n"
                    "<b>Hozirgi zamon:</b>\n"
                    "▸ Active: The chef <b>cooks</b> the meal.\n"
                    "▸ Passive: The meal <b>is cooked</b> by the chef.\n\n"
                    "<b>O'tgan zamon:</b>\n"
                    "▸ Active: Someone <b>broke</b> the window.\n"
                    "▸ Passive: The window <b>was broken</b>.\n\n"
                    "<b>Kelajak:</b>\n"
                    "▸ Active: They <b>will build</b> a new school.\n"
                    "▸ Passive: A new school <b>will be built</b>.\n\n"
                    "💡 <i>Kimning tomonidan: by + agent (bajaruvchi)</i>"
                ),
                "quiz": {
                    "title": "Passive Voice Quiz",
                    "questions": [
                        {"text": "This book ___ (write) by Tolstoy.", "options": ["wrote", "was written", "is writing", "has written"], "correct": 1},
                        {"text": "The cake ___ (eat) by the children.", "options": ["ate", "has eaten", "was eaten", "is eaten"], "correct": 2},
                        {"text": "A new hospital ___ (build) in our city next year.", "options": ["built", "is built", "will be built", "builds"], "correct": 2},
                    ]
                }
            },
        ],
        "quest": {
            "title": "🏆 B1: O'rta Daraja Ustasi",
            "description": "Present Perfect, shartli gaplar va majhul nisbatni o'zlashtiring. Chinakam ingliz tili biluvchi bo'ling!",
            "xp_reward": 150,
            "coin_reward": 30,
        }
    },

    "B2": {
        "lessons": [
            {
                "title": "Future Perfect & Future Continuous",
                "order_index": 1,
                "xp_reward": 40,
                "content": (
                    "🟠 <b>B2 — Kelajak Zamon Turlari</b>\n\n"
                    "<b>Future Continuous:</b> will be + V-ing\n"
                    "Kelajakda davom etib turuvchi harakat\n"
                    "▸ At 8 PM, I <b>will be watching</b> a movie.\n"
                    "▸ This time tomorrow, she <b>will be flying</b> to London.\n\n"
                    "<b>Future Perfect:</b> will have + V3\n"
                    "Kelajakda ma'lum vaqtgacha tugallangan harakat\n"
                    "▸ By Friday, I <b>will have finished</b> the project.\n"
                    "▸ By 2030, they <b>will have built</b> a new city.\n\n"
                    "<b>Farqi:</b>\n"
                    "▸ Continuous: o'sha vaqtda davom etmoqda\n"
                    "▸ Perfect: o'sha vaqtgacha tugallangan\n\n"
                    "💡 <i>By + vaqt: by tomorrow, by next year, by 2030</i>"
                ),
                "quiz": {
                    "title": "Future Tenses Quiz",
                    "questions": [
                        {"text": "By next year, they ___ (build) the new bridge.", "options": ["will build", "will have built", "will be building", "built"], "correct": 1},
                        {"text": "At 9 AM tomorrow, she ___ (present) her project.", "options": ["will present", "will have presented", "will be presenting", "presents"], "correct": 2},
                        {"text": "We ___ (finish) the report by Friday morning.", "options": ["will finish", "will have finished", "will be finishing", "finish"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Reported Speech (Bilvosita nutq)",
                "order_index": 2,
                "xp_reward": 40,
                "content": (
                    "🟠 <b>B2 — Bilvosita Nutq</b>\n\n"
                    "Birovning gapini o'zgartirgan holda aytish.\n\n"
                    "<b>Zamon o'zgarishlari:</b>\n"
                    "▸ \"I <b>am</b> tired\" → He said he <b>was</b> tired.\n"
                    "▸ \"I <b>will</b> go\" → She said she <b>would</b> go.\n"
                    "▸ \"I <b>have done</b> it\" → He said he <b>had done</b> it.\n\n"
                    "<b>So'roq gaplari:</b>\n"
                    "▸ \"Are you ready?\" → He asked if I <b>was</b> ready.\n"
                    "▸ \"Where do you live?\" → She asked where I <b>lived</b>.\n\n"
                    "<b>Buyruq gaplari:</b>\n"
                    "▸ \"Close the door!\" → He told me <b>to close</b> the door.\n"
                    "▸ \"Don't run!\" → She told us <b>not to run</b>.\n\n"
                    "💡 <i>Kalit so'zlar: said, told, asked, claimed, admitted</i>"
                ),
                "quiz": {
                    "title": "Reported Speech Quiz",
                    "questions": [
                        {"text": "'I am hungry.' → She said she ___ hungry.", "options": ["is", "was", "were", "has been"], "correct": 1},
                        {"text": "'Close the window.' → She told me ___ the window.", "options": ["closing", "closed", "to close", "close"], "correct": 2},
                        {"text": "'I will call you.' → He said he ___ call me.", "options": ["will", "would", "could", "should"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Advanced Conditionals (Type 3 & Mixed)",
                "order_index": 3,
                "xp_reward": 45,
                "content": (
                    "🟠 <b>B2 — Murakkab Shartli Gaplar</b>\n\n"
                    "<b>Third Conditional (O'tgandagi hayoliy holat):</b>\n"
                    "If + Past Perfect → would have + V3\n"
                    "▸ If I <b>had studied</b>, I <b>would have passed</b> the exam.\n"
                    "▸ If she <b>had left</b> earlier, she <b>wouldn't have missed</b> the train.\n\n"
                    "<b>Mixed Conditional:</b>\n"
                    "O'tgan → Hozir: If + Past Perfect → would + V1\n"
                    "▸ If I <b>had learned</b> to code, I <b>would be</b> a developer now.\n\n"
                    "Hozir → O'tgan: If + Past Simple → would have + V3\n"
                    "▸ If I <b>were</b> braver, I <b>would have spoken</b> up yesterday.\n\n"
                    "💡 <i>I wish + Past Perfect = o'tgandagi afsuslara uchun</i>\n"
                    "▸ I wish I <b>had studied</b> harder!"
                ),
                "quiz": {
                    "title": "Advanced Conditionals Quiz",
                    "questions": [
                        {"text": "If I ___ harder, I would have passed the exam.", "options": ["studied", "had studied", "would study", "have studied"], "correct": 1},
                        {"text": "If she had taken the job, she ___ in Paris now.", "options": ["would be", "would have been", "will be", "is"], "correct": 0},
                        {"text": "I wish I ___ more time yesterday.", "options": ["have", "had had", "would have", "will have"], "correct": 1},
                    ]
                }
            },
        ],
        "quest": {
            "title": "🔥 B2: Yuqori O'rta Daraja",
            "description": "Kelajak zamonlar, bilvosita nutq va murakkab shartli gaplarni o'zlashtiring!",
            "xp_reward": 200,
            "coin_reward": 40,
        }
    },

    "C1": {
        "lessons": [
            {
                "title": "Inversion & Cleft Sentences",
                "order_index": 1,
                "xp_reward": 50,
                "content": (
                    "🔴 <b>C1 — Inversiya va Ajratma Gaplar</b>\n\n"
                    "<b>Inversiya (Inversion):</b>\n"
                    "Grammatik tarkibni ta'kidlash uchun fe'l+ega tartibini almashtirish.\n\n"
                    "▸ <b>Never have I</b> seen such beauty. (Men hech qachon bunday go'zallik ko'rmaganman)\n"
                    "▸ <b>Rarely does he</b> make mistakes.\n"
                    "▸ <b>Not only did</b> she win, but she also broke the record.\n"
                    "▸ <b>Hardly had</b> I arrived when it started raining.\n\n"
                    "<b>Cleft Sentences (Ajratma gaplar):</b>\n"
                    "It is/was + X + that/who...\n"
                    "▸ <b>It was</b> John <b>who</b> called yesterday. (Kecha qo'ng'iroq qilgan John edi)\n"
                    "▸ <b>It is</b> hard work <b>that</b> leads to success.\n\n"
                    "What-cleft:\n"
                    "▸ <b>What I need</b> is a good rest.\n\n"
                    "💡 <i>Bu tuzilmalar rasmiy yozishma va nutqda ta'kid uchun ishlatiladi</i>"
                ),
                "quiz": {
                    "title": "Inversion Quiz",
                    "questions": [
                        {"text": "I'd rather you ___ tell anyone about this.", "options": ["don't", "didn't", "shouldn't", "not"], "correct": 1},
                        {"text": "___ had we left when the storm began.", "options": ["Hardly", "Rarely", "Never", "Seldom"], "correct": 0},
                        {"text": "It was ___ who solved the problem.", "options": ["her", "she", "hers", "herself"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Subjunctive Mood & Wish Clauses",
                "order_index": 2,
                "xp_reward": 50,
                "content": (
                    "🔴 <b>C1 — Subjunctive & Wish</b>\n\n"
                    "<b>Formal Subjunctive:</b>\n"
                    "Rasmiy tavsiya, talab, zaruratlardan keyin:\n"
                    "▸ I suggest that he <b>be</b> more careful.\n"
                    "▸ It is essential that she <b>arrive</b> on time.\n"
                    "▸ The committee recommends that he <b>resign</b>.\n\n"
                    "<b>Wish Clauses:</b>\n"
                    "▸ I wish I <b>were</b> taller. (Hozirgi armon) [not 'was'!]\n"
                    "▸ I wish I <b>had studied</b> medicine. (O'tgandagi armon)\n"
                    "▸ I wish he <b>would stop</b> making noise. (Kelajakdagi tilab-istak)\n\n"
                    "<b>If Only:</b>\n"
                    "▸ <b>If only</b> I <b>knew</b> the answer!\n"
                    "▸ <b>If only</b> they <b>had arrived</b> earlier.\n\n"
                    "💡 <i>Were is used for all subjects in formal/subjunctive: if I were, if she were</i>"
                ),
                "quiz": {
                    "title": "Subjunctive Quiz",
                    "questions": [
                        {"text": "I wish I ___ speak Japanese fluently.", "options": ["can", "could", "would", "will"], "correct": 1},
                        {"text": "It is important that every student ___ on time.", "options": ["is", "be", "was", "were"], "correct": 1},
                        {"text": "If only I ___ taken that opportunity!", "options": ["have", "had", "would have", "will have"], "correct": 1},
                    ]
                }
            },
            {
                "title": "Discourse Markers & Cohesion",
                "order_index": 3,
                "xp_reward": 50,
                "content": (
                    "🔴 <b>C1 — Matn Bog'lovchilar va Uyg'unlik</b>\n\n"
                    "<b>Qo'shimcha fikr uchun:</b>\n"
                    "▸ Furthermore / Moreover / In addition — Bundan tashqari\n"
                    "▸ What is more — Yana shuni aytish kerakki\n\n"
                    "<b>Ziddiyat uchun:</b>\n"
                    "▸ Nevertheless / Nonetheless — Shunga qaramay\n"
                    "▸ On the contrary — Aksincha\n"
                    "▸ Whereas / While — Holbuki\n\n"
                    "<b>Sabab-natija uchun:</b>\n"
                    "▸ Consequently / Therefore / As a result — Shuning uchun\n"
                    "▸ Hence — Demak\n\n"
                    "<b>Misol keltirish uchun:</b>\n"
                    "▸ For instance / For example — Masalan\n"
                    "▸ In particular / Notably — Xususan\n\n"
                    "<b>Xulosa uchun:</b>\n"
                    "▸ In conclusion / To sum up — Xulosa qilib\n"
                    "▸ All in all / Overall — Umuman olganda"
                ),
                "quiz": {
                    "title": "Discourse Markers Quiz",
                    "questions": [
                        {"text": "The weather was terrible. ___, we decided to go hiking.", "options": ["Therefore", "Nevertheless", "Consequently", "Furthermore"], "correct": 1},
                        {"text": "She worked hard. ___, she got promoted.", "options": ["However", "Whereas", "Consequently", "Moreover"], "correct": 2},
                        {"text": "___ the price is high, the quality is excellent.", "options": ["Therefore", "Although", "Consequently", "Furthermore"], "correct": 1},
                    ]
                }
            },
        ],
        "quest": {
            "title": "⚡ C1: Ilg'or Ingliz Tili",
            "description": "Inversiya, subjunctive va discourse markerlarni egallang. Professional darajaga o'ting!",
            "xp_reward": 250,
            "coin_reward": 50,
        }
    },
}


async def seed_all_levels(session: AsyncSession) -> None:
    """
    Barcha darajalar uchun dars, quiz va quest ma'lumotlarini tozalab, qaytadan qo'shadi.
    Bu barcha darajalar (A1-C1) uchun darslar va questlar to'liq va to'g'ri bo'lishini ta'minlaydi.
    """
    from sqlalchemy import delete
    from database.models import UserProgress, UserAchievement

    # Eski ma'lumotlarni tozalaymiz
    logger.info("Eski darslar, quizlar, questlar va progress ma'lumotlarini o'chirmoqdamiz...")
    await session.execute(delete(QuizAnswer))
    await session.execute(delete(QuizQuestion))
    await session.execute(delete(Quiz))
    await session.execute(delete(QuestStep))
    await session.execute(delete(Quest))
    await session.execute(delete(Lesson))
    await session.execute(delete(UserProgress))
    await session.execute(delete(UserAchievement))
    await session.commit()

    for level, data in SEED_DATA.items():
        logger.info(f"Seeding level {level}...")
        lesson_ids = []
        quiz_ids = []

        for lesson_data in data["lessons"]:
            quiz_data = lesson_data.pop("quiz")

            lesson = Lesson(
                title=lesson_data["title"],
                level=level,
                content=lesson_data["content"],
                order_index=lesson_data["order_index"],
                xp_reward=lesson_data["xp_reward"],
            )
            session.add(lesson)
            await session.flush()
            lesson_ids.append(lesson.id)

            quiz = Quiz(lesson_id=lesson.id, title=quiz_data["title"], level=level)
            session.add(quiz)
            await session.flush()
            quiz_ids.append(quiz.id)

            for q in quiz_data["questions"]:
                question = QuizQuestion(
                    quiz_id=quiz.id,
                    question_text=q["text"],
                    question_type="single"
                )
                session.add(question)
                await session.flush()

                for idx, opt in enumerate(q["options"]):
                    session.add(QuizAnswer(
                        question_id=question.id,
                        answer_text=opt,
                        is_correct=(idx == q["correct"])
                    ))

            # lesson_data.pop("quiz") ni qaytarib qo'yish (mutable dict)
            lesson_data["quiz"] = quiz_data

        # Quest qo'shish
        quest_info = data["quest"]
        quest = Quest(
            title=quest_info["title"],
            description=quest_info["description"],
            required_level=level,
            xp_reward=quest_info["xp_reward"],
            coin_reward=quest_info["coin_reward"],
            steps_count=len(data["lessons"]) * 2,  # har bir dars uchun lesson + quiz
            is_active=True,
        )
        session.add(quest)
        await session.flush()

        for i, (l_id, q_id) in enumerate(zip(lesson_ids, quiz_ids), 1):
            session.add(QuestStep(
                quest_id=quest.id,
                step_order=(i * 2) - 1,
                step_type="lesson",
                reference_id=l_id,
            ))
            session.add(QuestStep(
                quest_id=quest.id,
                step_order=i * 2,
                step_type="quiz",
                reference_id=q_id,
            ))

        await session.commit()
        logger.info(f"Level {level} seeded: {len(data['lessons'])} lessons, 1 quest. ✅")


async def seed_achievements(session: AsyncSession) -> None:
    """Achievementlar yo'q bo'lsa qo'shadi."""
    from sqlalchemy import select

    existing = await session.execute(select(Achievement).limit(1))
    if existing.scalar_one_or_none() is not None:
        return

    achievements = [
        Achievement(title="🌱 Birinchi Qadam", description="Birinchi darsni tugatish", condition_type="xp", condition_value=20),
        Achievement(title="📚 Bilimdon", description="500 XP ga erishish", condition_type="xp", condition_value=500),
        Achievement(title="🔥 Faol", description="7 kunlik streak", condition_type="streak", condition_value=7),
        Achievement(title="⭐ Yulduz", description="1000 XP ga erishish", condition_type="xp", condition_value=1000),
        Achievement(title="🏆 Chempion", description="5000 XP ga erishish", condition_type="xp", condition_value=5000),
        Achievement(title="💎 Oltin", description="30 kunlik streak", condition_type="streak", condition_value=30),
    ]
    session.add_all(achievements)
    await session.commit()
    logger.info("Achievements seeded. ✅")
