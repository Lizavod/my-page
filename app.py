import os
import random
from flask import Flask, render_template, redirect, url_for, session, jsonify, request
from authlib.integrations.flask_client import OAuth

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-only-key")

oauth = OAuth(app)

# ========== РЕГИСТРАЦИЯ ЯНДЕКСА ==========
oauth.register(
    name='yandex',
    client_id=os.environ.get("YANDEX_CLIENT_ID"),
    client_secret=os.environ.get("YANDEX_CLIENT_SECRET"),
    access_token_url='https://oauth.yandex.ru/token',
    authorize_url='https://oauth.yandex.ru/authorize',
    api_base_url='https://login.yandex.ru/',
    client_kwargs={'scope': 'login:info'},
)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login')
def login():
    redirect_uri = url_for('auth_callback', _external=True)
    return oauth.yandex.authorize_redirect(redirect_uri)


@app.route('/auth/callback')
def auth_callback():
    # 1. Обмен кода на токен
    token = oauth.yandex.authorize_access_token()

    # 2. Запрос профиля пользователя
    resp = oauth.yandex.get('info', token=token)
    profile = resp.json()

    # 3. Сохранение имени в сессию
    user_name = profile.get('real_name') or profile.get('display_name') or "Гость"
    session['user_name'] = user_name
    session['logged_in'] = True

    return redirect(url_for('magic_page'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/magic')
def magic_page():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    name = session.get('user_name', 'Таинственный незнакомец')
    return render_template('magic.html', name=name)


@app.route('/api/magic', methods=['POST'])
def api_magic():
    if not session.get('logged_in'):
        return jsonify({"error": "Не авторизован"}), 401

    data = request.get_json() or {}
    question = data.get('question', '').lower().strip()

    if not question:
        return jsonify({"answer": "Магия не работает в тишине. Задай вопрос!"})

    # --- БАЗА ОТВЕТОВ ---

    # 1. Время (Когда? Как скоро?)
    time_answers = [
        "Звезды говорят, что это случится на следующей неделе. Или в следующей жизни.",
        "Скоро. Очень скоро. Но тебе придется подождать.",
        "В тот самый момент, когда ты перестанешь об этом думать.",
        "Шар видит это в твоем будущем. Но календарь у меня сломан, так что точную дату не скажу.",
        "Через 10 000 часов. Начинай отсчитывать!"
    ]

    # 2. Причина (Почему? Зачем?)
    why_answers = [
        "Потому что Вселенная любит загадки. И тебя, конечно.",
        "Никто не знает наверняка. Даже я. Я же просто шар.",
        "Такова воля великого Кода. Не задавай лишних вопросов.",
        "Потому что ты слишком много об этом думаешь. Отпусти ситуацию.",
        "Просто потому что. Прими это и двигайся дальше."
    ]

    # 3. Способ (Как? Каким образом?)
    how_answers = [
        "Просто начни делать. Пошагово. Шар не даст тебе готовый код.",
        "Сначала сделай глубокий вдох. Потом выпей чаю. Потом делай.",
        "Магия говорит: разбей задачу на маленькие кусочки и съешь их по одному.",
        "Найди наставника или хорошую документацию. Это и есть твой путь.",
        "Никак. Это невозможно. Но ты попробуй, вдруг получится."
    ]

    # 4. Действие/Выбор (Что? Стоит ли?)
    what_answers = [
        "Делай то, что приносит тебе радость. Или пиццу. Пицца всегда работает.",
        "Выбирай вариант, который пугает тебя чуть меньше.",
        "Сделай это, но сначала выспись.",
        "Шар говорит 'Да', но Вселенная говорит 'Подожди до пятницы'.",
        "Ничего не делай. Просто посмотри, что будет."
    ]

    # 5. Субъект (Кто? Кого?)
    who_answers = [
        "Кто-то очень хороший. Возможно, это ты сам(а).",
        "Тот, о ком ты думаешь прямо сейчас. Не обманывай себя.",
        "Кто-то, кого ты пока не знаешь. Но скоро узнаешь.",
        "Никто. Ты один(а) в этой вселенной. (Шар шутит, конечно)."
    ]

    # 6. Бытовые вопросы (Что поесть? Что надеть?)
    daily_answers = [
        "Магия говорит: сегодня идеальный день для пиццы. Или для двух пицц.",
        "Твой путь к успеху лежит через печеньки. Много печенек.",
        "Закажи доставку. Ты заслужил(а) отдых сегодня.",
        "Съешь что-нибудь зелёное. Или шоколадное. Шар не очень разбирается в диетах.",
        "Выбирай то, что готовится быстрее всего."
    ]

    # 7. Будущее и мечты (Сбудется? Получится?)
    future_answers = [
        "Вселенная уже готовит для тебя это. Просто наберись терпения.",
        "Сбудется, но совсем не так, как ты себе представляешь.",
        "Вероятность 99%. Оставшийся 1% — это форс-мажор.",
        "Мечты сбудутся, если ты перестанешь проверять уведомления каждые 5 минут.",
        "Шар видит это в твоем будущем. И оно выглядит потрясающе!"
    ]

    # 8. Любовь
    love_answers = [
        "Кто-то тайно лайкает твои посты. Присмотрись внимательнее.",
        "Любовь уже рядом. Возможно, это пицца, которую ты закажешь сегодня.",
        "Твое сердце подскажет правильный путь. Слушай его, а не шар.",
        "Скоро ты встретишь кого-то особенного. Главное — не сиди дома."
    ]

    # 9. Общие ответы (если написали что-то совсем странное)
    general_answers = [
        "Туман рассеется, когда ты сделаешь первый шаг.",
        "Я вижу твою судьбу. Она запутана, но в ней точно есть место для чуда.",
        "Древние свитки молчат об этом. Возможно, тебе суждено написать свою историю.",
        "Ответ на этот вопрос скрыт в тумане времени... но я чувствую, что всё будет хорошо."
    ]

    # --- ЛОГИКА ВЫБОРА ---

    answer = None
    first_word = question.split()[0] if question.split() else ""

    # 1. Вопросительные слова в начале вопроса задают категорию
    if first_word.startswith("когда") or "через сколько" in question or "как скоро" in question:
        answer = random.choice(time_answers)
    elif first_word.startswith("почему") or first_word.startswith("зачем"):
        answer = random.choice(why_answers)
    elif first_word.startswith("как"):
        answer = random.choice(how_answers)
    elif first_word.startswith("кто") or first_word.startswith("кого"):
        answer = random.choice(who_answers)

    # 2. Для «что / стоит ли» сначала уточняем по ключевым словам
    elif first_word.startswith("что") or first_word.startswith("стоит"):
        if any(word in question for word in ['поесть', 'ужин', 'обед', 'завтрак', 'еду', 'надеть']):
            answer = random.choice(daily_answers)
        elif any(word in question for word in ['стоит ли', 'делать', 'начинать', 'кодить']):
            answer = random.choice(what_answers)
        elif any(word in question for word in ['любов', 'отношен', 'встрет', 'свидан']):
            answer = random.choice(love_answers)
        elif any(word in question for word in ['сбудет', 'получится', 'будет ли', 'удастся']):
            answer = random.choice(future_answers)
        else:
            answer = random.choice(what_answers)

    # 3. Если вопрос не начинается с вопросительного слова — ищем ключевые слова
    elif any(word in question for word in ['любов', 'отношен', 'встрет', 'свидан']):
        answer = random.choice(love_answers)
    elif any(word in question for word in ['поесть', 'ужин', 'обед', 'завтрак', 'еду', 'надеть']):
        answer = random.choice(daily_answers)
    elif any(word in question for word in ['сбудет', 'получится', 'будет ли', 'удастся']):
        answer = random.choice(future_answers)
    elif any(word in question for word in ['стоит ли', 'делать', 'начинать', 'кодить']):
        answer = random.choice(what_answers)

    # 4. Если ничего не подошло — общий ответ
    if not answer:
        answer = random.choice(general_answers)

    return jsonify({"answer": answer})


@app.route('/api/card', methods=['POST'])
def api_card():
    if not session.get('logged_in'):
        return jsonify({"error": "Не авторизован"}), 401

    cards = [
        # === КЛАССИЧЕСКИЕ, НО С ЮМОРОМ ===
        {"name": "Звезда", "meaning": "Сегодня твой путь освещен. Удача на твоей стороне, даже баги испугаются твоего сияния!", "emoji": "🌟"},
        {"name": "Колесница", "meaning": "Двигайся вперед, не сворачивай. Но не забудь сохранить проект перед этим.", "emoji": "🏇"},
        {"name": "Шут", "meaning": "День для экспериментов и безумств. Попробуй новый фреймворк или наконец выспись.", "emoji": "🃏"},
        {"name": "Маг", "meaning": "Ты сам(а) создаешь свою реальность. Начни писать код или хотя бы открой VS Code.", "emoji": "🧙‍♂️"},
        {"name": "Луна", "meaning": "Сегодня могут быть иллюзии и обман. Не доверяй стеку, который не тестировал.", "emoji": "🌙"},
        {"name": "Солнце", "meaning": "Отличный день! Энергия бьет ключом. Не трать её на соцсети, потрать на дедлайн.", "emoji": "☀️"},

        # === ПРОГРАММИСТСКИЕ ===
        {"name": "Повешенный", "meaning": "Твой код завис? Это знак. Отойди от компьютера, выпей чаю, и решение придет само.", "emoji": "🙃"},
        {"name": "Башня", "meaning": "Осторожно! Возможен внезапный рефакторинг или падение сервера. Сделай бэкап!", "emoji": "🗼"},
        {"name": "Император", "meaning": "Пора навести порядок в коде. Удали ненужные комментарии и наконец напиши документацию.", "emoji": "👑"},
        {"name": "Дьявол", "meaning": "Сегодня тебя будет искушать мысль «работает же, не трогай». Сопротивляйся!", "emoji": "😈"},
        {"name": "Суд", "meaning": "Пришло время для код-ревью. Твой код будет оценен по достоинству (или нет).", "emoji": "⚖️"},

        # === ЖИЗНЕННЫЕ / СТУДЕНЧЕСКИЕ ===
        {"name": "Колесо Фортуны", "meaning": "Сегодня повезет! Возможно, дедлайн перенесут или преподаватель не придет на пару.", "emoji": "🎡"},
        {"name": "Отшельник", "meaning": "День уединения. Надень наушники, закрой уведомления и погрузись в свою задачу.", "emoji": "🧘"},
        {"name": "Влюбленные", "meaning": "Время сделать выбор. Пицца или суши? Python или JavaScript? Выбирай сердцем.", "emoji": "❤️"},
        {"name": "Мир", "meaning": "Ты достиг гармонии. Твой проект готов, дедлайн сдан, и можно спокойно поспать. (Шутка, расслабляться рано).", "emoji": "🌍"},
        {"name": "Смерть", "meaning": "Это не конец, а начало. Время закрыть старый проект и начать что-то новое.", "emoji": "💀"},

        # === АБСУРДНЫЕ / ПРИКОЛЬНЫЕ ===
        {"name": "Восьмерка Мечей", "meaning": "Ты застрял(а) в бесконечном цикле. Остановись, сделай глубокий вдох и перезагрузи голову.", "emoji": "⚔️"},
        {"name": "Тройка Чаш", "meaning": "Время для вечеринки или встречи с друзьями. Твой код подождет до завтра.", "emoji": "🥂"},
        {"name": "Туз Пентаклей", "meaning": "Ждет приятная находка. Возможно, ты найдешь баг, который искал 3 дня, или забудешь про него.", "emoji": "🪙"},
        {"name": "Паж Мечей", "meaning": "Будь осторожен с сообщениями. Не пиши гневные комментарии в чат, сохрани их в черновик.", "emoji": "🗡️"},
        {"name": "Королева Кубков", "meaning": "День эмоций. Позволь себе поплакать над грустным фильмом или покричать от радости, что код собрался.", "emoji": "👸"},
        {"name": "Пятерка Мечей", "meaning": "Спор с коллегой или одногруппником ни к чему не приведет. Лучше промолчи и сделай по-своему.", "emoji": "🤺"}
    ]
    card = random.choice(cards)
    return jsonify(card)


if __name__ == '__main__':
    app.run(debug=True)
