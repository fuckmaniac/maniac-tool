import asyncio
import re
from telethon import TelegramClient, events, types
from telethon.tl.types import MessageEntityPhone, MessageEntityEmail
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch
from yt_dlp import YoutubeDL
import os
import requests
from datetime import datetime, timedelta
import random
import html

# Конфигурация
API_ID = 21078127
API_HASH = "3705d046e19ec815a37848d50ddfc580"
SESSION_NAME = "my_user_bot"

# Создатель и учитель
CREATOR = "@fuckedmaniac"
TEACHER = "@angel_xranytel"

# Состояния
ANTIBOMBER_ENABLED = False
OBFUSCATE_ENABLED = False
AUTO_REPLY_ENABLED = False
AUTO_REPLY_RULES = {}
reminders = {}

# Завуалированный текст
def obfuscate_text(text):
    if not OBFUSCATE_ENABLED:
        return text
        
    mapping = {
        'а': '4', 'е': '3', 'и': '1', 'о': '0',
        'с': '5', 'к': '|{', 'л': '7', 'г': '9',
        'з': '3', 'ь': '6', 'я': '9|', 'т': '7',
        'в': '8', 'р': '2', 'б': '6', 'д': '9',
        'ч': '4', 'ю': '10', 'щ': 'ш', 'ж': 'ж',
        'э': '3', 'й': 'й', 'у': 'у', 'ф': 'ф',
        'ы': 'ы', 'п': 'п', 'н': 'н', 'м': 'м',
        'ц': 'ц', 'ш': 'ш', 'ъ': 'ъ', 'ё': 'ё',
        ' ': ' ', '.': '.', ',': ',', '!': '!',
        '?': '?', ':': ':', ';': ';', '-': '-',
        '(': '(', ')': ')', '[': '[', ']': ']',
        '{': '{', '}': '}', '<': '<', '>': '>',
        '/': '/', '\\': '\\', '|': '|', '@': '@',
        '#': '#', '$': '$', '%': '%', '^': '^',
        '&': '&', '*': '*', '_': '_', '+': '+',
        '=': '=', '"': '"', "'": "'", '`': '`',
        '~': '~'
    }
    result = []
    for char in text.lower():
        result.append(mapping.get(char, char))
    return ''.join(result)

# Клиент Telegram
client = TelegramClient(
    SESSION_NAME, 
    API_ID, 
    API_HASH,
    device_model="Xiaomi Redmi Note 9 Pro",
    system_version="Android 10",
    app_version="Telegram 8.4.1",
    lang_code="ru"
)

# Меню с красивым оформлением и названием Maniac Tool
@client.on(events.NewMessage(pattern=r'\.start'))
async def start_handler(event):
    text = f"""
╔══════════════════════╗
║    🚀 MANIAC TOOL    ║
║    Version 2.0       ║
╚══════════════════════╝

✨ *Мощный юзербот для Telegram* ✨

🏆 **Создатель:** {CREATOR}
🎓 **Учитель:** {TEACHER}

📜 **Доступные разделы:**
🔹 `.menu` - Показать это меню
🔹 `.help` - Список всех команд
🔹 `.secret` - Секретные команды  
🔹 `.media` - Медиа команды
🔹 `.antibomber` - Защита от бомберов
🔹 `.reminders_menu` - Система напоминаний
🔹 `.autoreply` - Настройки автоответчика

💫 **Для подробной информации используйте** `.help`

⚡ *Maniac Tool - Расширяем возможности Telegram!* ⚡
    """
    await event.reply(text)

# Команда помощи с красивым оформлением и названием
@client.on(events.NewMessage(pattern=r'\.help'))
async def help_handler(event):
    help_text = """
╔══════════════════════╗
║    🚀 MANIAC TOOL    ║
║      Помощь         ║
╚══════════════════════╝

📚 **ДОСТУПНЫЕ КОМАНДЫ** 📚

🎯 **Основные:**
🔸 `.start` - Запустить бота
🔸 `.menu` - Показать меню
🔸 `.help` - Справка по командам
🔸 `.mydevice` - Информация об устройстве

🔐 **Секретные команды:**
🔸 `.flood [число] [текст]` - Флуд сообщениями
🔸 `.who [@юзернейм]` - Информация о пользователе
🔸 `.pic [@юзернейм]` - Получить аватарку
🔸 `.call` - Упомянуть всех участников чата
🔸 `.fuck on/off` - Включить/выключить завуалированный текст

🎬 **Медиа:**
🔸 `.ytv [ссылка]` - Скачать видео с YouTube
🔸 `.ytm [название]` - Скачать музыку с YouTube
🔸 `.song [название]` - Альтернативный способ скачать музыку
🔸 `.install` - Скачать файл (ответом на сообщение)

🛡️ **Защита:**
🔸 `.self on/off` - Включить/выключить защиту от бомберов

⏰ **Напоминания:**
🔸 `.remind [время] [текст]` - Установить напоминание
🔸 `.reminders` - Показать активные напоминания
🔸 `.cancel_remind [ID]` - Отменить напоминание

🤖 **Авоответчик:**
🔸 `.autoreply on/off` - Включить/выключить автоответчик
🔸 `.add_reply [ключ]=[ответ]` - Добавить правило ответа
🔸 `.del_reply [ключ]` - Удалить правило ответа
🔸 `.list_reply` - Показать правила ответа
🔸 `.autoreply_menu` - Меню автоответчика

📝 Пример: `.remind 10m Сделать домашку`
⏱️ Форматы времени: s (секунды), m (минуты), h (часы), d (дни)

⚡ *Maniac Tool - Расширяем возможности Telegram!* ⚡
    """
    await event.reply(help_text)

# Удаление/изменение своих сообщений
@client.on(events.NewMessage(outgoing=True, pattern=r'\.(help|menu|start|secret|media|antibomber|reminders_menu|autoreply|autoreply_menu|add_reply|del_reply|list_reply)'))
async def edit_own_messages(event):
    await asyncio.sleep(1)
    try:
        await event.delete()
    except:
        pass

# Автоответчик
@client.on(events.NewMessage(incoming=True))
async def auto_reply_handler(event):
    if not AUTO_REPLY_ENABLED:
        return
        
    if event.is_private and not event.out:
        message_text = event.text.lower()
        for keyword, response in AUTO_REPLY_RULES.items():
            if keyword.lower() in message_text:
                await event.reply(response)
                break

# Включение/выключение автоответчика
@client.on(events.NewMessage(pattern=r'\.autoreply\s+(on|off)'))
async def autoreply_switch(event):
    global AUTO_REPLY_ENABLED
    mode = event.pattern_match.group(1)
    AUTO_REPLY_ENABLED = (mode == 'on')
    status = "включен" if AUTO_REPLY_ENABLED else "выключен"
    await event.reply(f"🤖 Автоответчик {status}")

# Добавление правила ответа
@client.on(events.NewMessage(pattern=r'\.add_reply\s+(.+)'))
async def add_reply_rule(event):
    try:
        args = event.pattern_match.group(1).split('=', 1)
        if len(args) < 2:
            return await event.reply("❌ Используйте: `.add_reply ключ=ответ`")
        
        keyword = args[0].strip()
        response = args[1].strip()
        
        if not keyword or not response:
            return await event.reply("❌ Ключ и ответ не могут быть пустыми")
        
        AUTO_REPLY_RULES[keyword] = response
        await event.reply(f"✅ Добавлено правило: `{keyword}` → `{response}`")
    except Exception as e:
        await event.reply(f"❌ Ошибка: {str(e)}")

# Удаление правила ответа
@client.on(events.NewMessage(pattern=r'\.del_reply\s+(.+)'))
async def del_reply_rule(event):
    keyword = event.pattern_match.group(1).strip()
    if keyword in AUTO_REPLY_RULES:
        del AUTO_REPLY_RULES[keyword]
        await event.reply(f"✅ Правило `{keyword}` удалено")
    else:
        await event.reply(f"❌ Правило `{keyword}` не найдено")

# Список правил ответа
@client.on(events.NewMessage(pattern=r'\.list_reply'))
async def list_reply_rules(event):
    if not AUTO_REPLY_RULES:
        await event.reply("📝 Правила автоответчика отсутствуют")
    else:
        rules_text = "╔══════════════════════╗\n"
        rules_text += "║   🤖 АВТООТВЕТЧИК   ║\n"
        rules_text += "║    Правила          ║\n"
        rules_text += "╚══════════════════════╝\n\n"
        
        for i, (keyword, response) in enumerate(AUTO_REPLY_RULES.items(), 1):
            rules_text += f"{i}. 🔸 `{keyword}` → `{response}`\n"
        
        rules_text += "\n⚡ *Maniac Tool - Расширяем возможности Telegram!* ⚡"
        await event.reply(rules_text)

# Меню автоответчика
@client.on(events.NewMessage(pattern=r'\.autoreply_menu'))
async def autoreply_menu_handler(event):
    text = """
╔══════════════════════╗
║   🤖 АВТООТВЕТЧИК   ║
╚══════════════════════╝

🔸 `.autoreply on/off` - Включить/выключить автоответчик
🔸 `.add_reply ключ=ответ` - Добавить правило ответа
🔸 `.del_reply ключ` - Удалить правило ответа  
🔸 `.list_reply` - Показать правила ответа

📝 **Пример:**
`.add_reply привет=Привет! Как дела?`
`.add_reply как дела=Отлично! А у тебя?`

⚡ *Maniac Tool - Расширяем возможности Telegram!* ⚡
    """
    await event.reply(text)

# Включение/выключение завуалированного текста
@client.on(events.NewMessage(pattern=r'\.fuck\s+(on|off)'))
async def obfuscate_switch(event):
    global OBFUSCATE_ENABLED
    mode = event.pattern_match.group(1)
    OBFUSCATE_ENABLED = (mode == 'on')
    status = "включен" if OBFUSCATE_ENABLED else "выключен"
    await event.reply(f"🔣 Завуалированный текст {status}")

# Автозамена текста
@client.on(events.NewMessage(outgoing=True))
async def text_obfuscator(event):
    if event.text.startswith('.'):
        return
        
    obfuscated = obfuscate_text(event.text)
    if obfuscated != event.text:
        await event.edit(obfuscated)

# Защита от бомберов
@client.on(events.NewMessage(incoming=True))
async def antibomber_handler(event):
    if not ANTIBOMBER_ENABLED:
        return
        
    if event.message.text and any(word in event.message.text.lower() for word in [
        'подтвердите', 'авторизац', 'заявк', 'подтвержден', 'код', 'верифик', 'проверк'
    ]):
        buttons = await event.get_buttons()
        if buttons:
            for row in buttons:
                for button in row:
                    if 'отклон' in button.text.lower() or 'cancel' in button.text.lower():
                        await button.click()
                        await event.reply("❌ Заявка отклонена автоматически")
                        return

# Включение/выключение защиты
@client.on(events.NewMessage(pattern=r'\.self\s+(on|off)'))
async def antibomber_switch(event):
    global ANTIBOMBER_ENABLED
    mode = event.pattern_match.group(1)
    ANTIBOMBER_ENABLED = (mode == 'on')
    status = "включена" if ANTIBOMBER_ENABLED else "выключена"
    await event.reply(f"🛡️ Защита {status}")

# Флуд сообщениями
@client.on(events.NewMessage(pattern=r'\.flood\s+(\d+)\s+(.+)'))
async def flood_handler(event):
    count = int(event.pattern_match.group(1))
    text = event.pattern_match.group(2)
    
    if count > 20:
        return await event.reply("❌ Максимальное количество сообщений: 20")
    
    await event.reply(f"🌀 Начинаю флуд ({count} сообщений)...")
    
    for i in range(count):
        await event.respond(f"{text} ({i+1}/{count})")
        await asyncio.sleep(0.5)
    
    await event.reply("✅ Флуд завершен")

# Информация о пользователе
@client.on(events.NewMessage(pattern=r'\.who\s+(@?\w+)'))
async def whois_handler(event):
    username = event.pattern_match.group(1).lstrip('@')
    try:
        user = await client.get_entity(username)
        info = f"""
👤 **Информация о пользователе:**
**Имя:** {user.first_name}
**Фамилия:** {user.last_name or 'Нет'}
**Username:** @{user.username}
**ID:** {user.id}
**Телефон:** {user.phone or 'Скрыто'}
**Бот:** {'Да' if user.bot else 'Нет'}
**Верифицирован:** {'Да' if user.verified else 'Нет'}
**Ограничен:** {'Да' if user.restricted else 'Нет'}
        """
        await event.reply(info)
    except:
        await event.reply("❌ Пользователь не найден")

# Получить аватарку
@client.on(events.NewMessage(pattern=r'\.pic\s+(@?\w+)'))
async def pic_handler(event):
    username = event.pattern_match.group(1).lstrip('@')
    try:
        user = await client.get_entity(username)
        photo = await client.download_profile_photo(user, file=bytes)
        if photo:
            await event.reply(file=photo)
        else:
            await event.reply("❌ У пользователя нет аватарки")
    except:
        await event.reply("❌ Не удалось получить фото")

# Упоминание всех участников чата
@client.on(events.NewMessage(pattern=r'\.call'))
async def call_all_handler(event):
    if not event.is_group:
        return await event.reply("❌ Эта команда работает только в группах")
    
    try:
        participants = await client.get_participants(event.chat_id)
        mentions = []
        for user in participants:
            if not user.bot and not user.deleted:
                if user.username:
                    mentions.append(f"@{user.username}")
                else:
                    mentions.append(f"[{user.first_name}](tg://user?id={user.id})")
        
        if mentions:
            message = "📢 Участники чата:\n\n" + "\n".join(mentions)
            await event.reply(message)
        else:
            await event.reply("❌ Не удалось получить список участников")
    except Exception as e:
        await event.reply(f"❌ Ошибка: {str(e)}")

# Скачать файл
@client.on(events.NewMessage(pattern=r'\.install'))
async def install_handler(event):
    if not event.is_reply:
        return await event.reply("❌ Ответьте на сообщение с файлом")
    
    replied = await event.get_reply_message()
    if not replied.media:
        return await event.reply("❌ В сообщении нет файла")
    
    await event.reply("📥 Скачиваю...")
    try:
        file = await client.download_media(replied.media)
        await event.reply(f"✅ Файл сохранен как: {file}")
    except Exception as e:
        await event.reply(f"❌ Ошибка при скачивании: {str(e)}")

# Система напоминаний
@client.on(events.NewMessage(pattern=r'\.remind\s+(\d+)([smhd])\s+(.+)'))
async def set_reminder(event):
    amount = int(event.pattern_match.group(1))
    unit = event.pattern_match.group(2)
    text = event.pattern_match.group(3)
    
    multipliers = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}
    delay = amount * multipliers[unit]
    
    reminder_id = str(datetime.now().timestamp())
    reminders[reminder_id] = {
        'chat_id': event.chat_id,
        'text': text,
        'time': datetime.now() + timedelta(seconds=delay)
    }
    
    asyncio.create_task(send_reminder(reminder_id, delay))
    
    units = {'s': 'секунд', 'm': 'минут', 'h': 'часов', 'd': 'дней'}
    await event.reply(f"⏰ Напоминание установлено на {amount} {units[unit]}: {text}")

async def send_reminder(reminder_id, delay):
    await asyncio.sleep(delay)
    reminder = reminders.get(reminder_id)
    if reminder:
        await client.send_message(reminder['chat_id'], f"⏰ Напоминание: {reminder['text']}")
        del reminders[reminder_id]

@client.on(events.NewMessage(pattern=r'\.reminders'))
async def show_reminders(event):
    if not reminders:
        return await event.reply("⏰ Нет активных напоминаний")
    
    text = "⏰ Активные напоминания:\n\n"
    for i, (reminder_id, reminder) in enumerate(reminders.items(), 1):
        time_left = reminder['time'] - datetime.now()
        hours, remainder = divmod(time_left.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        text += f"{i}. ID: {reminder_id[:8]}... | Через: {int(hours)}ч {int(minutes)}м {int(seconds)}с | Текст: {reminder['text']}\n"
    
    await event.reply(text)

@client.on(events.NewMessage(pattern=r'\.cancel_remind\s+(\S+)'))
async def cancel_reminder(event):
    reminder_id = event.pattern_match.group(1)
    if reminder_id in reminders:
        del reminders[reminder_id]
        await event.reply(f"✅ Напоминание {reminder_id[:8]}... отменено")
    else:
        await event.reply("❌ Напоминание с таким ID не найдено")

# Информация об устройстве
@client.on(events.NewMessage(pattern=r'\.mydevice'))
async def my_device_handler(event):
    device_info = f"""
📱 **Информация об устройстве:**
**Модель:** Xiaomi Redmi Note 9 Pro
**Система:** Android 10
**Версия приложения:** Telegram 8.4.1
**Язык:** ru
    """
    await event.reply(device_info)

# Запуск бота
if __name__ == '__main__':
    os.makedirs("downloads", exist_ok=True)
    print("🟢 UserBot запущен...")
    print("🚀 Maniac Tool готов к работе!")
    client.start()
    client.run_until_disconnected()