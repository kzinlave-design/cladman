# elderly_hiderman.py
import logging
import random
import string
from telegram import ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, ConversationHandler

TOKEN = "8902723565:AAHoxVpPtcpawp1BSMfiGzRnsmpQp69PjKY"
ADMIN_ID = "vibemetaxyz"  # или можно заменить на 6383778253 (числовой ID)

# Города РФ + пункт "Свой город"
CITIES = [
    "Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург", "Казань",
    "Нижний Новгород", "Челябинск", "Омск", "Самара", "Ростов-на-Дону",
    "Уфа", "Красноярск", "Пермь", "Воронеж", "Волгоград",
    "Свой вариант ✏️"  # после Казани появляется возможность вписать любое место
]

WAIT_CITY, WAIT_PRODUCT, WAIT_CUSTOM_CITY = range(3)

def start(update, context):
    # Разбиваем клавиатуру по 2 кнопки в ряд
    keyboard = [CITIES[i:i+2] for i in range(0, len(CITIES), 2)]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    update.message.reply_text("🏚️ Пожилой Кладмен.\nВыберите ваш город/посёлок/деревню:", reply_markup=reply_markup)
    return WAIT_CITY

def city_handler(update, context):
    city = update.message.text
    if city == "Свой вариант ✏️":
        update.message.reply_text("Введите название вашего населённого пункта вручную:")
        return WAIT_CUSTOM_CITY
    else:
        context.user_data['city'] = city
        return show_products(update, context)

def custom_city_handler(update, context):
    custom_city = update.message.text.strip()
    if len(custom_city) < 2:
        update.message.reply_text("Слишком короткое название. Попробуйте ещё раз:")
        return WAIT_CUSTOM_CITY
    context.user_data['city'] = custom_city
    return show_products(update, context)

def show_products(update, context):
    query = update.callback_query
    if query:
        query.answer()
        message = query.message
        user_id = query.from_user.id
    else:
        message = update.message
        user_id = update.message.from_user.id

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🧊 меф 0.5г - 800₽", callback_data='mef_0.5')],
        [InlineKeyboardButton("🧊 меф 1г - 1200₽", callback_data='mef_1')],
        [InlineKeyboardButton("🧊 меф 2г - 1800₽", callback_data='mef_2')]
    ])
    message.reply_text("✅ Найдено 8000 кладов по вашему запросу!\nВыберите позицию:", reply_markup=keyboard)
    return WAIT_PRODUCT

def product_handler(update, context):
    query = update.callback_query
    query.answer()
    data = query.data
    city = context.user_data.get('city', 'Не указан')
    user = query.from_user
    if data == 'mef_0.5':
        name, price = "меф 0.5 грамма", "800"
    elif data == 'mef_1':
        name, price = "меф 1 грамм", "1200"
    else:
        name, price = "меф 2 грамма", "1800"
    order_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    # Фейковая задержка
    query.edit_message_text(text="⏳ Заказ создаётся, ждите...")
    # Отправляем сообщение о создании
    context.bot.send_message(chat_id=user.id, text=f"✅ Заказ создан!\n🎫 Ваш код заказа: `{order_code}`", parse_mode='Markdown')
    context.bot.send_message(chat_id=user.id, text=f"📞 Для получения клада напишите этот код админу:\n@vibemetaxyz\n\nУкажите код: `{order_code}`", parse_mode='Markdown')
    # Отправка админу
    try:
        admin = context.bot.get_chat(ADMIN_ID)  # можно заменить на числовой ID 6383778253
        admin_text = (f"📦 НОВЫЙ ЗАКАЗ\n"
                      f"👤 Пользователь: {user.full_name} (@{user.username or 'нет'}) ID: {user.id}\n"
                      f"📍 Город: {city}\n"
                      f"📦 Товар: {name}\n"
                      f"💰 Цена: {price}₽\n"
                      f"🎫 Код заказа: {order_code}")
        context.bot.send_message(admin.id, admin_text)
    except Exception as e:
        # Если админ по юзернейму не найден, пробуем отправить по числовому ID
        try:
            context.bot.send_message(6383778253, f"Ошибка с юзернеймом, но заказ:\n{admin_text}")
        except:
            pass
    return ConversationHandler.END

def cancel(update, context):
    update.message.reply_text("Действие отменено.")
    return ConversationHandler.END

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher
    conv = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            WAIT_CITY: [MessageHandler(Filters.text & ~Filters.command, city_handler)],
            WAIT_CUSTOM_CITY: [MessageHandler(Filters.text & ~Filters.command, custom_city_handler)],
            WAIT_PRODUCT: [CallbackQueryHandler(product_handler)]
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    dp.add_handler(conv)
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
