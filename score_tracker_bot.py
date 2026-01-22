import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import Updater, CommandHandler, CallbackContext
import random
import os

# Функция для поиска аудио на сайте
def search_audio(query):
    url = f'https://zvukogram.com/?s={query}'
    response = requests.get(url)
    
    if response.status_code != 200:
        return "Ошибка при запросе на сайт."

    soup = BeautifulSoup(response.content, 'html.parser')
    # Находим все ссылки на аудио, например, по тегу <a> или <audio>
    audio_links = []

    # Допустим, ссылки на аудио находятся в теге <a> с определённым классом
    for link in soup.find_all('a', class_='audio-link-class'):  # Замените на актуальный класс или тег
        audio_links.append(link['href'])
    
    if not audio_links:
        return "Не найдено аудио по запросу."
    
    return audio_links

# Функция для отправки случайной шутки
def get_jokes():
    jokes = [
        "Как поймать кошку? Просто подождите, пока она не замурлыкает.",
        "Почему программисты не могут плавать? Потому что у них всегда проблемы с состоянием потока.",
        "Что делает кот на компьютере? Печатает мышь!"
    ]
    return random.choice(jokes)

# Функция для отправки голосового сообщения
def send_voice(update: Update, context: CallbackContext, audio_url: str) -> None:
    user_id = update.message.from_user.id  # Получаем id пользователя
    chat_id = update.message.chat_id
    
    # Загружаем аудио с сайта
    audio_response = requests.get(audio_url)
    
    # Сохраняем файл на диск
    audio_file_path = f"temp_audio_{user_id}.ogg"
    with open(audio_file_path, 'wb') as f:
        f.write(audio_response.content)
    
    # Отправляем голосовое сообщение
    with open(audio_file_path, 'rb') as f:
        context.bot.send_voice(chat_id=chat_id, voice=f)
    
    # Удаляем временный файл после отправки
    os.remove(audio_file_path)

# Функция, которая обрабатывает команду поиска аудио
def search(update: Update, context: CallbackContext) -> None:
    query = " ".join(context.args)
    
    if not query:
        update.message.reply_text("Пожалуйста, введите запрос для поиска аудио.")
        return

    audio_links = search_audio(query)
    
    if isinstance(audio_links, list):
        # Отправляем первое найденное аудио как голосовое сообщение
        send_voice(update, context, audio_links[0])
    else:
        # Если была ошибка
        update.message.reply_text(audio_links)

# Функция для отправки шутки
def joke(update: Update, context: CallbackContext) -> None:
    joke = get_jokes()
    update.message.reply_text(joke)

# Основная функция запуска бота
def main():
    # Замените YOUR_TOKEN на токен вашего бота
    updater = Updater("YOUR_TOKEN", use_context=True)
    dp = updater.dispatcher
    
    # Обработчик команд
    dp.add_handler(CommandHandler("search", search))
    dp.add_handler(CommandHandler("joke", joke))
    
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
