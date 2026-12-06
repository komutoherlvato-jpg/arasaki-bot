import telebot
from telebot import types

# ===== НАСТРОЙКИ =====
BOT_TOKEN = "9047107011:AAG0cxhgzWh_-TZRA8TYa0P0oiOlLdUN0Ls"
FLOOD_LINK = "https://t.me/+nXMrmv_I7w0xMzcy"
COMPLAINT_GROUP_ID = -5432876434

bot = telebot.TeleBot(BOT_TOKEN)

user_state = {}
complaint_map = {}

WELCOME_TEXT = (
    "*Доброго времени суток! ⊹ ࣪ ˖⊹₊*\n\n"
    "_Добро пожаловать в Arasaki flood!_\n"
    "_Просим заполнить анкету:_\n\n"
    "_1. Роль_\n"
    "_2. Юзернейм_\n"
    "_3. Дата рождения (без года)_\n"
    "_4. Цитата по желанию_\n\n"
    "*Хорошего пребывания! ˎˊ˗*"
)

@bot.message_handler(commands=["start"])
def start(message):
    user_state[message.from_user.id] = "waiting_anketa"
    bot.send_message(
        message.chat.id,
        WELCOME_TEXT,
        parse_mode="Markdown"
    )

@bot.message_handler(content_types=["text", "photo", "video", "document",
                                    "audio", "voice", "sticker", "animation"])
def handle_message(message):
    uid = message.from_user.id
    state = user_state.get(uid)

    if state == "waiting_anketa":
        bot.forward_message(COMPLAINT_GROUP_ID, message.chat.id, message.message_id)
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("➡️ Перейти в Arasaki flood", url=FLOOD_LINK))
        bot.send_message(
            message.chat.id,
            "_Спасибо за анкету! ✅_\n\n"
            "_Теперь вы можете отправлять жалобы сюда — мы их получим._\n\n"
            "*Ссылка на флуд-группу:*",
            parse_mode="Markdown",
            reply_markup=markup
        )
        user_state[uid] = "complaint_mode"
        return

    if state == "complaint_mode":
        sent = bot.forward_message(
            COMPLAINT_GROUP_ID,
            message.chat.id,
            message.message_id
        )
        complaint_map[sent.message_id] = uid
        bot.send_message(
            message.chat.id,
            "_Ваша жалоба принята. Ожидайте ответа._",
            parse_mode="Markdown"
        )
        return

    bot.send_message(
        message.chat.id,
        "_Пожалуйста, нажмите /start, чтобы начать._",
        parse_mode="Markdown"
    )

@bot.message_handler(
    func=lambda m: m.chat.id == COMPLAINT_GROUP_ID and m.reply_to_message is not None,
    content_types=["text", "photo", "video", "document", "audio", "voice", "sticker"]
)
def reply_from_admin(message):
    replied_id = message.reply_to_message.message_id
    target_uid = complaint_map.get(replied_id)

    if not target_uid:
        bot.reply_to(message, "❌ Не удалось найти пользователя для этого сообщения.")
        return

    try:
        bot.copy_message(target_uid, message.chat.id, message.message_id)
        bot.reply_to(message, "✅ Ответ отправлен пользователю.")
    except Exception as e:
        bot.reply_to(message, f"⚠️ Ошибка: {e}")

if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()
