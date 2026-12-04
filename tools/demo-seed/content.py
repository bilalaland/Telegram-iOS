# Demo data for Telegram's TEST servers: fictional people and chats, Almaty, December 2026.
# Everything here is made up. Test accounts can be opened by anyone, so never put real data here.

ME = "me"

# key: (phone offset, first name, last name, bio, avatar art, how `me` saves the contact)
ACCOUNTS = {
    "me":      (1, "Алихан", "Сейтов", "Продуктовый дизайнер · Алматы · концепты в коде", ("AS", "#5B8CFF", "#9A5BFF"), None),
    "mom":     (2, "Гульнара", "Сейтова", "Пеку баурсаки по выходным", ("ГС", "#FF8A65", "#FF5277"), "Мама ❤️"),
    "sister":  (3, "Дана", "Сейтова", "архитектура · 3 курс · не трогать мою зарядку", ("ДС", "#FFB74D", "#FF7043"), "Дана 🐣"),
    "aigerim": (4, "Айгерим", "Нурланова", "Product Manager · всё по roadmap", ("АН", "#26C6DA", "#3949AB"), "Айгерим (PM)"),
    "arman":   (5, "Арман", "Касымов", "iOS-разработчик · билд с девятого раза", ("АК", "#66BB6A", "#00897B"), "Арман iOS"),
    "danya":   (6, "Даня", "Ким", "сноуборд · игры · кофе", ("ДК", "#AB47BC", "#EC407A"), "Даня"),
    "saule":   (7, "Сауле", "Ахметова", "Председатель ОСИ «Алатау Парк»", ("СА", "#8D6E63", "#FF7043"), "Сауле (ОСИ)"),
    "timur":   (8, "Тимур", "Беков", "Бегу каждое утро. Даже в -15", ("ТБ", "#FFA726", "#F4511E"), "Тимур 🏃"),
}

# Scenes are played in order; the chat list ends up sorted with the last scene on top.
# Message fields:
#   from, text, photo (art name), doc (file name), geo (lat, lon), poll {question, options, votes},
#   label (to refer to it later), reply_to (label), react {account: emoji}, pin, forward (channel key, label),
#   unread: from this message on, `me` has not read the chat.
SCENES = [
    {
        "type": "channel", "key": "digest", "title": "Тех-дайджест 2026 ⚡",
        "about": "Технологии без паники. Раз в день, коротко, с юмором.",
        "owner": "arman", "members": ["me", "danya", "aigerim", "timur"], "photo": "avatar_digest",
        "messages": [
            {"from": "arman", "text": "🧠 Неделя в AI: агенты научились бронировать столики, но всё ещё не могут решить, где поесть. Как и мы."},
            {"from": "arman", "photo": "liquid_glass", "label": "glass",
             "text": "📱 Liquid Glass теперь везде. Дизайнеры спорят: это стекло или просто очень дорогой blur? Пишите в комментариях (их нет, это канал)."},
            {"from": "arman", "text": "🛠 Лайфхак недели: если билд упал, попросите ИИ объяснить ошибку. Упал второй раз — попросите ИИ объяснить, почему он объяснил неправильно."},
            {"from": "arman", "text": "❄️ Алматы: выпал снег, а вместе с ним и все планы на дорогу. Совет: работайте из дома, ваш агент всё равно сходит на созвон за вас."},
            {"from": "arman", "photo": "digest_card", "unread": True,
             "text": "📊 Итоги 2026 в одной картинке. Главный тренд года: «а давай я просто соберу это в коде»."},
        ],
    },
    {
        "type": "group", "key": "zhk", "title": "ЖК Алатау Парк 🏢",
        "owner": "saule", "members": ["me", "timur", "arman"], "photo": "avatar_zhk",
        "messages": [
            {"from": "saule", "text": "Уважаемые жильцы! Завтра с 10:00 до 14:00 отключат горячую воду 🚿"},
            {"from": "timur", "text": "Опять? Это уже традиция, как оливье"},
            {"from": "saule", "text": "Также просьба не оставлять самокаты у лифта. Чей зелёный? 🛴", "label": "scooter"},
            {"from": "arman", "text": "Не мой. Мой синий, и он дома. Как и я", "reply_to": "scooter", "react": {"timur": "😁"}},
            {"from": "saule", "geo": (43.2389, 76.8897)},
            {"from": "saule", "text": "Снег будут вывозить отсюда, машины переставьте, пожалуйста 🙏"},
            {"from": "timur", "text": "Вывозить снег? В Алматы? Звучит как фантастика", "react": {"arman": "🤣", "me": "😁"}},
            {"from": "saule", "poll": {"question": "Ставим ёлку во дворе?",
                                       "options": ["Да, конечно 🎄", "Да, но пусть скидываются другие", "Ёлка уже стоит у меня дома"],
                                       "votes": {"me": 0, "timur": 1, "arman": 2}}},
            {"from": "saule", "text": "Итоги завтра. И кто-нибудь, заберите уже зелёный самокат 😤", "unread": True},
        ],
    },
    {
        "type": "group", "key": "run", "title": "Бег по утрам 🏃",
        "owner": "timur", "members": ["me", "danya"], "photo": "avatar_run",
        "messages": [
            {"from": "timur", "text": "Завтра в 7:00, Терренкур. Обещают -12, но мы же не сахарные", "label": "plan"},
            {"from": "danya", "text": "Я сахарный", "reply_to": "plan"},
            {"from": "me", "text": "Я тоже. Можно я морально побегу?"},
            {"from": "timur", "photo": "run_card", "text": "Сегодняшний результат. Без вас было скучно", "react": {"me": "🔥", "danya": "🔥"}},
            {"from": "timur", "text": "Правило новое: кто не бежит, тот покупает всем кофе ☕", "unread": True},
        ],
    },
    {
        "type": "private", "with": "sister",
        "messages": [
            {"from": "sister", "text": "Ты мне так и не вернул зарядку"},
            {"from": "me", "text": "Какую зарядку"},
            {"from": "sister", "text": "Белую. С Type-C. Которая теперь одна на все устройства 😤"},
            {"from": "sister", "text": "🙄"},
            {"from": "me", "text": "Привезу на Новый год, честно", "react": {"sister": "👌"}},
            {"from": "sister", "photo": "cake", "text": "Тренирую торт к Новому году. Как тебе?"},
            {"from": "me", "text": "Выглядит как торт, который надо съесть до Нового года", "react": {"sister": "🤣"}},
        ],
    },
    {
        "type": "private", "with": "arman",
        "messages": [
            {"from": "arman", "text": "Слушай, а ты правда сам код пишешь?"},
            {"from": "me", "text": "Я пишу, что хочу. Код пишет агент 🤖"},
            {"from": "arman", "text": "То есть я теперь ревьюю код агента, которого попросил дизайнер. 2026, ты прекрасен"},
            {"from": "arman", "text": "Вот исходники Telegram, если что: https://github.com/TelegramMessenger/Telegram-iOS", "react": {"me": "🙏"}},
            {"from": "me", "text": "Спасибо! Собираю на бесплатном маке в GitHub, кстати"},
            {"from": "arman", "text": "Сколько собирается?"},
            {"from": "me", "text": "Пока не знаю. Я успел сварить кофе, выпить его и сварить ещё"},
            {"from": "arman", "text": "Значит, всё нормально. Добро пожаловать в iOS-разработку ☕"},
        ],
    },
    {
        "type": "private", "with": "aigerim",
        "messages": [
            {"from": "aigerim", "text": "Алихан, сможешь до пятницы показать фичу в рабочем прототипе? Хочу показать руководству"},
            {"from": "me", "text": "Да! Соберу на GitHub, там бесплатный Mac 😅"},
            {"from": "aigerim", "text": "Я ничего не поняла, но звучит бюджетно. Отлично 👍", "react": {"me": "🤣"}},
            {"from": "aigerim", "text": "И пожалуйста, без макетов в этот раз. Только живое"},
            {"from": "me", "text": "Эра мокапов закончилась, я в курсе 😎"},
        ],
    },
    {
        "type": "private", "with": "mom",
        "messages": [
            {"from": "mom", "text": "Сынок, как работа?"},
            {"from": "me", "text": "Нормально, мам. Делаю концепт для Telegram"},
            {"from": "mom", "text": "Это который мессенджер? Скажи им, чтобы шрифт сделали крупнее 👓"},
            {"from": "me", "text": "Это уже можно в настройках 😄"},
            {"from": "mom", "text": "Ладно. Одевайся тепло, обещают -15 ❄️", "react": {"me": "❤"}},
        ],
    },
    {
        "type": "private", "with": "danya",
        "messages": [
            {"from": "danya", "text": "Го на Шымбулак в субботу? Снега навалило"},
            {"from": "me", "text": "Если не будет ревью 😩"},
            {"from": "danya", "photo": "mountains", "text": "Вот что ты пропускаешь", "react": {"me": "😍"}},
            {"from": "me", "forward": ("digest", "glass")},
            {"from": "danya", "text": "Ахах, у меня на телефоне всё стеклянное, даже настроение"},
            {"from": "danya", "text": "Отправь на ревью своего агента"},
            {"from": "me", "text": "Он может. Но Айгерим сразу поймёт: я слишком вежливый"},
            {"from": "danya", "text": "Ну что, едем? 🏂", "unread": True},
        ],
    },
    {
        "type": "group", "key": "design", "title": "Дизайн-команда 🎨",
        "owner": "aigerim", "members": ["me", "arman"], "photo": "avatar_design",
        "messages": [
            {"from": "aigerim", "text": "Всем привет! Дизайн-ревью нового онбординга сегодня в 15:00 📅", "label": "review", "pin": True},
            {"from": "arman", "text": "Опять онбординг? Мы его в 2025-м переделывали трижды"},
            {"from": "aigerim", "text": "Это было в прошлой жизни. Теперь онбординг должен объяснять, что агент — не человек 🙃"},
            {"from": "me", "text": "Я собрал прототип прямо в коде, без макетов. Ссылку скину после обеда"},
            {"from": "arman", "text": "В коде?? Кто ты и что ты сделал с нашим дизайнером", "react": {"aigerim": "🤣", "me": "😎"}},
            {"from": "aigerim", "photo": "moodboard", "text": "Референсы по стеклу, держите"},
            {"from": "arman", "text": "Стекло на стекле под стеклом. В Купертино бы гордились"},
            {"from": "arman", "text": "Кстати, проект собрался с первого раза"},
            {"from": "arman", "text": "Шутка. С девятого", "react": {"me": "🫡", "aigerim": "😭"}},
            {"from": "aigerim", "poll": {"question": "Где корпоратив 27 декабря?",
                                         "options": ["Караоке 🎤", "Шымбулак ⛷", "Онлайн, у каждого свой агент 🤖", "Дома под пледом"],
                                         "votes": {"me": 1, "arman": 3}}},
            {"from": "me", "doc": "Онбординг_v7_финал_точно_финал.pdf", "label": "v7"},
            {"from": "aigerim", "text": "v7?? 😭", "reply_to": "v7", "react": {"arman": "🤣"}},
            {"from": "aigerim", "text": "Напоминаю: ревью через 15 минут! Камеры включаем 🙏", "unread": True},
        ],
    },
    {
        "type": "group", "key": "family", "title": "Семья ❤️",
        "owner": "mom", "members": ["me", "sister"], "photo": "avatar_family",
        "messages": [
            {"from": "mom", "text": "Дети, Новый год встречаем у нас! Кто что приносит?"},
            {"from": "sister", "text": "Я торт 🎂"},
            {"from": "me", "text": "Я тогда салаты", "label": "salads"},
            {"from": "mom", "text": "Салаты я сама. Ты принеси себя и хорошее настроение", "reply_to": "salads", "react": {"sister": "🤣"}},
            {"from": "sister", "text": "И гирлянду, которую ты забрал в прошлом году 😏"},
            {"from": "mom", "photo": "tree", "text": "Уже нарядила!", "react": {"sister": "😍", "me": "❤"}},
            {"from": "mom", "text": "Алихан, ты поел?", "unread": True},
        ],
    },
    {
        "type": "saved",
        "messages": [
            {"from": "me", "text": "Идея: щипок по сетке стикеров, чтобы менять их размер 🔍"},
            {"from": "me", "text": "Telegram Designers принимают рабочий код и видео. Макеты не принимают"},
            {"from": "me", "text": "Купить: гирлянду, мандарины, зарядку Дане 🔌"},
        ],
    },
]

# Folders for `me`: (id, title, chat references). "@key" is a group or channel, a plain key is a person.
FOLDERS = [
    (2, "Работа", ["@design", "@digest", "aigerim", "arman"]),
    (3, "Личное", ["@family", "@run", "@zhk", "mom", "sister", "danya"]),
]

# Stories live 24 hours, so refresh them before recording (the workflow's "stories only" switch).
STORIES = [
    ("me", "story_concept", "Делаю концепт для Telegram 👀"),
    ("danya", "story_mountains", "Шымбулак сегодня ❄️🏔"),
    ("aigerim", "story_coffee", "Режим дедлайна ☕💻"),
    ("mom", "story_tree", "Ёлка готова 🎄"),
    ("arman", "story_build", "Билд зелёный ✅ (с девятого раза)"),
    ("timur", "story_run", "-12°C, 10 км. Кто со мной завтра?"),
    ("sister", "story_cake", "Тренирую торт к Новому году 🎂"),
]
