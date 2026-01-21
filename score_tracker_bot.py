import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import random  # Для случайного выбора анекдота
import re  # Для работы с регулярными выражениями

# Токен от BotFather
TOKEN = '8124634568:AAEz4ug4za0bcGf_-t2MV-YcFm6UpSfcLFg'

# Словарь для хранения отправленных шуток для каждого пользователя
user_sent_jokes = {}

def get_jokes(user_id):
    url = "https://www.anekdot.ru/"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Находим все элементы, содержащие анекдоты
    jokes = soup.find_all('div', class_='topicbox')
    
    # Если анекдоты найдены, возвращаем случайный
    if jokes:
        # Получаем случайный анекдот
        joke = random.choice(jokes).text.strip()
        
        # Убираем все лишнее, включая имена авторов и другие фразы
        joke = re.sub(r"(\s*—\s*[\w\s]+)$", "", joke)  # Убираем "— автор"
        joke = re.sub(r"\s*★{2,}\s*$", "", joke)  # Убираем звезды (★★)
        joke = re.sub(r"\s*([A-Za-z0-9]+)$", "", joke)  # Убираем возможные никнеймы
        joke = re.sub(r"(читать далее|основано на реальных событиях|источник|поделиться)[^\w\s]*", "", joke, flags=re.IGNORECASE)
        
        # Дополнительно убираем ссылки, если они присутствуют
        joke = re.sub(r"http\S+", "", joke)  # Убираем ссылки
        
        # Убираем лишние пробелы
        joke = ' '.join(joke.split())
        
        # Если для этого пользователя уже есть шутки, которые он получил
        if user_id in user_sent_jokes:
            # Проверяем, чтобы шутка не повторялась
            while joke in user_sent_jokes[user_id]:
                joke = random.choice(jokes).text.strip()
                joke = re.sub(r"(\s*—\s*[\w\s]+)$", "", joke)
                joke = re.sub(r"\s*★{2,}\s*$", "", joke)  # Убираем звезды
                joke = re.sub(r"\s*([A-Za-z0-9]+)$", "", joke)  # Убираем никнеймы
                joke = re.sub(r"(читать далее|основано на реальных событиях|источник|поделиться)[^\w\s]*", "", joke, flags=re.IGNORECASE)
                joke = re.sub(r"http\S+", "", joke)  # Убираем ссылки
                joke = ' '.join(joke.split())  # Убираем лишние пробелы
        
        # Если пользователь еще не получал шутки, создаем для него новый список
        if user_id not in user_sent_jokes:
            user_sent_jokes[user_id] = []
        
        # Добавляем шутку в список отправленных для этого пользователя
        user_sent_jokes[user_id].append(joke)
        
        return joke
    return "Извините, не удалось найти анекдоты."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я могу рассказать тебе анекдот. Напиши /joke, и я его пришлю!")

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id  # Получаем id пользователя
    joke = get_jokes(user_id)
    await update.message.reply_text(joke)

# Настройка бота с тайм-аутом
application = Application.builder().token(TOKEN).build()

# Обработчики команд
start_handler = CommandHandler('start', start)
joke_handler = CommandHandler('joke', joke)

# Добавляем обработчики
application.add_handler(start_handler)
application.add_handler(joke_handler)

# Запускаем бота с тайм-аутом
application.run_polling(timeout=30)  # Установлен тайм-аут в 30 секунд
