import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup
import json
import sqlite3
from datetime import datetime

# Константы
TOKEN = '8042536318:AAHwfG7YHfv0echkxYB6fgVF-Ofkyy3Vyt8'
DB_NAME = 'quiz_results.db'
QUESTIONS_FILE = 'questions.json'
STOP_BUTTON = "❌ STOP"

# Инициализация бота
bot = telebot.TeleBot(TOKEN)

# Глобальные переменные
user_data = {}  # Хранит информацию о пользователях (ФИО, группа, очки)
active_tests = set()  # Отслеживает активные тесты
questions = []  # Вопросы будут загружены при старте


# Клавиатуры
def main_menu_keyboard():
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("📜 Правила", callback_data="rules"),
        InlineKeyboardButton("📖 Теория", callback_data="theory"),
        InlineKeyboardButton("📊 Статистика", callback_data="stats")
    )
    markup.row(
        InlineKeyboardButton("🌐 Веб-статистика", url="http://пудж.рф:5000/"),
        InlineKeyboardButton("📞 Поддержка", callback_data="contact")
    )
    markup.row(
        InlineKeyboardButton("✍️ Регистрация", callback_data="register")
    )
    return markup


def back_to_menu_keyboard():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🏠 В главное меню", callback_data="start"))
    return markup


def stats_keyboard(has_results=False):
    markup = InlineKeyboardMarkup()
    if has_results:
        markup.row(
            InlineKeyboardButton("🧹 Очистить результаты", callback_data="clear"),
            InlineKeyboardButton("🏠 В главное меню", callback_data="start")
        )
    else:
        markup.add(InlineKeyboardButton("🏠 В главное меню", callback_data="start"))
    return markup


def test_finished_keyboard():
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🔄 Пройти тест заново", callback_data="register"),
        InlineKeyboardButton("📊 Моя статистика", callback_data="stats")
    )
    markup.row(
        InlineKeyboardButton("🌐 Веб-версия", url="http://пудж.рф:5000/"),
        InlineKeyboardButton("🏠 В главное меню", callback_data="start")
    )
    return markup



# Функции для работы с БД
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            full_name TEXT,
            group_name TEXT,
            score INTEGER,
            total_questions INTEGER,
            test_date TIMESTAMP
        )
        ''')
        conn.commit()


def save_result(chat_id, full_name, group_name, score, total_questions):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
        INSERT INTO results (chat_id, full_name, group_name, score, total_questions, test_date)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (chat_id, full_name, group_name, score, total_questions, datetime.now()))
        conn.commit()


def get_user_stats(chat_id):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
        SELECT full_name, group_name, score, total_questions, test_date 
        FROM results 
        WHERE chat_id = ?
        ORDER BY test_date DESC
        LIMIT 10
        ''', (chat_id,))
        return cursor.fetchall()


def clear_user_results(chat_id):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
        DELETE FROM results 
        WHERE chat_id = ?
        ''', (chat_id,))
        conn.commit()
        return cursor.rowcount


# Функции для работы с вопросами
def load_questions():
    try:
        with open(QUESTIONS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Ошибка загрузки вопросов: {e}")
        return [{
            "text": "❌ Вопросы не загружены",
            "options": ["Попробовать снова", "Обратиться к администратору"],
            "correct": 0
        }]


# Обработчики команд
@bot.message_handler(commands=["start"])
def start_command(message):
    bot.send_message(
        message.chat.id,
        f"🖥️💾 Привет, <b>{message.from_user.first_name}</b>! Добро пожаловать в мир C++! 🚀🔢 \n"
        "Готов проверить свои знания и прокачать навыки программирования? 🧠💡 Этот бот поможет "
        "тебе стать настоящим мастером <b>C++</b>!! 🔥💻\n\n"
        "<em>Бот лучше использовать с выключенным VPN.</em>",
        parse_mode="html",
        reply_markup=main_menu_keyboard()
    )


@bot.message_handler(commands=["web"])
def web_command(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📊 Открыть веб-статистику", url="http://пудж.рф:5000/"))

    bot.send_message(
        message.chat.id,
        "🌐 Результаты тестирования доступны по кнопке ниже:\n"
        "Для преподавателей доступна полная статистика.",
        reply_markup=markup
    )


@bot.message_handler(commands=["help"])
def help_command(message):
    help_text = "<b>Вот список команд:</b>\n" \
                "/help - <em>список команд</em>\n" \
                "/start - <em>запуск бота</em>\n" \
                "/contact - <em>связь с автором</em>\n" \
                "/theory - <em>теория</em>\n" \
                "/rules - <em>правила викторины</em>\n" \
                "/register - <em>регистрация команды</em>\n" \
                "/stats - <em>ваша статистика</em>\n" \
                "/clear - <em>очистить результаты тестов</em>\n" \
                "/web - <em>веб-страница с результатами</em>"

    bot.send_message(message.chat.id, help_text, parse_mode="html")


@bot.message_handler(commands=["stats"])
def stats_command(message):
    results = get_user_stats(message.chat.id)

    if not results:
        bot.send_message(
            message.chat.id,
            "У вас пока нет сохранённых результатов тестирования.",
            reply_markup=back_to_menu_keyboard()
        )
        return

    response = "📊 Ваши результаты тестирования:\n\n"
    for idx, result in enumerate(results):
        full_name, group_name, score, total_questions, test_date = result
        response += (
            f"#{idx + 1}\n"
            f"👤 {full_name} ({group_name})\n"
            f"🏆 Результат: {score}/{total_questions}\n"
            f"📅 Дата: {test_date}\n\n"
        )

    bot.send_message(
        message.chat.id,
        response,
        reply_markup=stats_keyboard(has_results=True)
    )


@bot.message_handler(commands=["clear"])
def clear_command(message):
    deleted_count = clear_user_results(message.chat.id)
    if deleted_count > 0:
        bot.send_message(
            message.chat.id,
            f"🧹 Удалено {deleted_count} результатов тестирования.",
            reply_markup=back_to_menu_keyboard()
        )
    else:
        bot.send_message(
            message.chat.id,
            "У вас нет результатов для удаления.",
            reply_markup=back_to_menu_keyboard()
        )


# Обработчики callback-запросов
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    chat_id = call.message.chat.id

    if call.data == "stats":
        # Используем уже существующую функцию stats_command
        results = get_user_stats(chat_id)

        if not results:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=call.message.message_id,
                text="У вас пока нет сохранённых результатов тестирования.",
                reply_markup=back_to_menu_keyboard()
            )
            return

        response = "📊 Ваши результаты тестирования:\n\n"
        for idx, result in enumerate(results):
            full_name, group_name, score, total_questions, test_date = result
            response += (
                f"#{idx + 1}\n"
                f"👤 {full_name} ({group_name})\n"
                f"🏆 Результат: {score}/{total_questions}\n"
                f"📅 Дата: {test_date}\n\n"
            )

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text=response,
            reply_markup=stats_keyboard(has_results=True)
        )

    elif call.data == "start":
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text=f"🖥️💾 Привет, <b>{call.from_user.first_name}</b>! Добро пожаловать в мир C++! 🚀🔢 \n"
                 "Готов проверить свои знания и прокачать навыки программирования? 🧠💡 Этот бот поможет "
                 "тебе стать настоящим мастером <b>C++</b>!! 🔥💻\n\n"
                 "<em>Бот лучше использовать с выключенным VPN.</em>",
            parse_mode="html",
            reply_markup=main_menu_keyboard()
        )

    elif call.data == "rules":
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="📜 <b>Правила пользования ботом C++:</b>\n\n"
                 "1️⃣ Тест содержит 50 вопросов по C++.\n"
                 "2️⃣ Каждый вопрос имеет до 4 вариантов ответа.\n"
                 "3️⃣ За каждый правильный ответ вы получаете 1 балл.\n"
                 "4️⃣ В конце теста вы увидите ваш общий результат.\n"
                 "5️⃣ Не используйте сторонние источники информации.",
            parse_mode="html",
            reply_markup=back_to_menu_keyboard()
        )

    elif call.data == "theory":
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("Перейти к теории 🔗", url="https://metanit.com/cpp/tutorial/1.1.php"),
            InlineKeyboardButton("Назад", callback_data="start")
        )
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="Прежде чем приступить к тестированию, изучите основы синтаксиса C++! 📜💻",
            reply_markup=markup
        )

    elif call.data == "contact":
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="Нашли <b>ошибки</b> в боте?\n"
                 "Напишите автору: @Cart00nTG\n"
                 "Спасибо за обратную связь! :3",
            parse_mode="html",
            reply_markup=back_to_menu_keyboard()
        )

    elif call.data == "register":
        if chat_id in active_tests:
            bot.answer_callback_query(call.id, "❌ Вы уже проходите тест. Завершите текущий тест перед началом нового.")
            return

        active_tests.add(chat_id)
        user_data[chat_id] = {"score": 0, "question_index": 0}
        bot.send_message(chat_id, "📝 Введите вашу фамилию и имя (например: Иванов Иван):")
        bot.register_next_step_handler(call.message, get_full_name)

    elif call.data == "clear":
        deleted_count = clear_user_results(chat_id)
        if deleted_count > 0:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=call.message.message_id,
                text=f"🧹 Удалено {deleted_count} результатов тестирования.",
                reply_markup=back_to_menu_keyboard()
            )
        else:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=call.message.message_id,
                text="У вас нет результатов для удаления.",
                reply_markup=back_to_menu_keyboard()
            )


# Функции для тестирования
def get_full_name(message):
    chat_id = message.chat.id
    user_data[chat_id]["name"] = message.text
    bot.send_message(chat_id, "📚 Теперь введи свою группу. Например: ИС-38. 🏫")
    bot.register_next_step_handler(message, get_group)


def get_group(message):
    chat_id = message.chat.id
    user_data[chat_id]["group"] = message.text
    ask_question(chat_id)


def ask_question(chat_id):
    user = user_data[chat_id]
    index = user["question_index"]

    if index < len(questions):
        question = questions[index]
        markup = ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)

        for i, option in enumerate(question["options"]):
            markup.add(f"{i + 1}) {option}")

        markup.add(STOP_BUTTON)

        bot.send_message(chat_id, question['text'], reply_markup=markup)
        bot.register_next_step_handler_by_chat_id(chat_id, check_answer)
    else:
        finish_test(chat_id)


def check_answer(message):
    chat_id = message.chat.id
    user = user_data[chat_id]

    if message.text == STOP_BUTTON:
        return finish_test(chat_id)

    index = user["question_index"]
    question = questions[index]

    try:
        answer_index = int(message.text.split(")")[0]) - 1
        if answer_index == question["correct"]:
            user["score"] += 1
    except (ValueError, IndexError):
        bot.send_message(chat_id, "📌 Пожалуйста, выбери вариант ответа, нажав на кнопку. ✅")
        return ask_question(chat_id)

    user["question_index"] += 1
    ask_question(chat_id)


def finish_test(chat_id):
    if chat_id not in user_data:
        return

    user = user_data[chat_id]
    score = user["score"]
    total_questions = len(questions)

    save_result(chat_id, user["name"], user["group"], score, total_questions)

    # Формируем сообщение с результатами
    message_text = (
        f"🏁 Тест завершён!\n\n"
        f"🎉 Поздравляю, {user['name']} из группы {user['group']}! 🏆\n"
        f"Ты набрал {score} из {total_questions} баллов. 🎯\n\n"
    )



    # Отправляем сообщение пользователю
    bot.send_message(
        chat_id,
        message_text,
        reply_markup=test_finished_keyboard()
    )

    active_tests.discard(chat_id)
    user_data.pop(chat_id, None)


# Обработчик текстовых сообщений
@bot.message_handler(func=lambda message: True)
def text_messages(message):
    text = message.text.lower()
    if text == "привет":
        bot.send_message(message.chat.id, f"Привет, {message.from_user.first_name}!")
    elif text == "автор":
        bot.reply_to(message, "Мой создатель: @Cart00nTG")


# Инициализация и запуск бота
if __name__ == "__main__":
    init_db()
    questions = load_questions()
    print("Бот запущен и готов к работе!")
    bot.infinity_polling()