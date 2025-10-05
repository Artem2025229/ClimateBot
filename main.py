# Импорты
import telebot 
import random
from challenges import select
from facts import vybor
from quiz_data import select2
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import feedparser
from datetime import datetime, timedelta


bot = telebot.TeleBot("8216945229:AAFX3Q7gGsNU-P56G1pzV_V0_WsgMgfIArg")

# Команды

# Старт
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message,
        "👋 Привет, я ClimateBot 🌍"
        "Моя цель — помочь человекам понять проблему глобального потепления и как с ней бороться"
        "📋 Для списка доступных команд нажмите или введите /help"
    )
# Помощь
@bot.message_handler(commands=['help'])
def send_help(message):
    bot.reply_to(message, 
        "📚 Вот список доступных команд:"
        " /start — начать чат"
        " /help — показать список команд"
        " /fact — случайный факт о глобальном потеплении 🌡️"
        " /challenge — эко-челлендж для выполнения ♻️"
        " /quiz — вопрос о глобальном потеплении 🧠"
        " /news — свежая новость про планету и природу 📰"
    )

# Факт
@bot.message_handler(commands=['fact'])    
def send_fact(message):
    bot.send_message(message.chat.id, vybor())

# Челлендж
@bot.message_handler(commands=['challenge'])    
def send_challenge(message):
    bot.send_message(message.chat.id, select())

# Квиз
@bot.message_handler(commands=['quiz'])
def quiz(message):
    question = select2()  
    markup = InlineKeyboardMarkup()
    for i, option in enumerate(question["options"]):
        markup.add(InlineKeyboardButton(text=option, callback_data=f"quiz_{i}_{question['correct']}"))
    bot.send_message(message.chat.id, question["question"], reply_markup=markup)

# Обработка ответа квиз
@bot.callback_query_handler(func=lambda call: call.data.startswith("quiz_"))
def handle_quiz_answer(call):
    _, selected, correct = call.data.split("_")
    selected = int(selected)
    correct = int(correct)

# Сравнение выбранного варианта ответа с правильным
    if selected == correct:
        bot.edit_message_text("✅ Верно!", call.message.chat.id, call.message.message_id)
    else:
        bot.edit_message_text("❌ Неверно.", call.message.chat.id, call.message.message_id)


# Словарь для хранения времени последнего запроса новостей
user_last_news = {}

def get_climate_news():
#Источники
    feeds = [
        ("RFI 🌍", "https://www.rfi.fr/ru/rss"),
        ("UN Climate 🧭", "https://news.un.org/feed/subscribe/en/news/topic/climate-change/feed/rss.xml"),
        ("National Geographic 🔬", "https://www.nationalgeographic.com/environment/rss/")
    ]
# Список для хранения новостей
    news_items = []

    for source_name, url in feeds:  # Просмотр каждого источника
        feed = feedparser.parse(url)  # Парсинг RSS-ленты
        for entry in feed.entries[:2]:  # Первые 2 новости
            news_items.append({
                "title": entry.title,  # Заголовок
                "summary": entry.get("summary", ""),  # Краткое описание
                "link": entry.link,  # Ссылка на статью
                "source": source_name  # Название источника
            })

    return news_items

# Новости
@bot.message_handler(commands=['news'])
def send_news(message):
    user_id = message.chat.id
    now = datetime.now()

# Проверка получения новостей за последних 2 дня
    if user_id in user_last_news:
        last_time = user_last_news[user_id]
        if now - last_time < timedelta(days=2):
            bot.send_message(user_id, "🕒 Новости доступны раз в 2 дня. Попробуй позже 🌍")
            return

    user_last_news[user_id] = now # Обновление вреаени последнего запроса
    
# Отправка новостей
    news_items = get_climate_news()
    for item in news_items:
        text = (
            f"📰 {item['title']}"
            f"📌 Источник: {item['source']}"
            f"📝 {item['summary']}"
            f"🔗 Подробнее: {item['link']}"
        )
        bot.send_message(user_id, text)

bot.polling()
