import requests
import time
import random
import string
import json

TOKEN = "8902723565:AAHoxVpPtcpawp1BSMfiGzRnsmpQp69PjKY"
ADMIN_ID = 6383778253  # числовой ID

CITIES = ["Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург", "Казань", "Свой вариант ✏️"]

user_data = {}
user_state = {}

def send_message(chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    try:
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        print(f"Ошибка отправки: {e}")

def show_city_keyboard(chat_id):
    keyboard = {
        "keyboard": [[city] for city in CITIES],
        "resize_keyboard": True,
        "one_time_keyboard": False
    }
    send_message(chat_id, "🏚️ Пожилой Кладмен. Выберите город/посёлок/деревню:", reply_markup=keyboard)

def show_products(chat_id):
    inline_keyboard = {
        "inline_keyboard": [
            [{"text": "🧊 меф 0.5г - 800₽", "callback_data": "mef_0.5"}],
            [{"text": "🧊 меф 1г - 1200₽", "callback_data": "mef_1"}],
            [{"text": "🧊 меф 2г - 1800₽", "callback_data": "mef_2"}]
        ]
    }
    send_message(chat_id, "✅ Найдено 8000 кладов по вашему запросу!\nВыберите позицию:", reply_markup=inline_keyboard)

def send_order_to_admin(user_id, user_name, city, product, price, order_code):
    text = (f"📦 НОВЫЙ ЗАКАЗ\n"
            f"👤 {user_name} (ID: {user_id})\n"
            f"📍 Город: {city}\n"
            f"📦 Товар: {product}\n"
            f"💰 Цена: {price}₽\n"
            f"🎫 Код заказа: {order_code}")
    send_message(ADMIN_ID, text)

def handle_message(chat_id, text, first_name):
    if text == "/start":
        user_data.pop(chat_id, None)
        user_state.pop(chat_id, None)
        show_city_keyboard(chat_id)
        return
    if user_state.get(chat_id) == "awaiting_custom_city":
        city = text.strip()
        if len(city) >= 2:
            user_data[chat_id] = {"city": city}
            user_state.pop(chat_id, None)
            show_products(chat_id)
        else:
            send_message(chat_id, "Слишком короткое название. Попробуйте ещё раз:")
        return
    # Обработка выбора города из клавиатуры
    if text in CITIES:
        if text == "Свой вариант ✏️":
            user_state[chat_id] = "awaiting_custom_city"
            send_message(chat_id, "Введите название вашего населённого пункта вручную:")
        else:
            user_data[chat_id] = {"city": text}
            show_products(chat_id)
    else:
        send_message(chat_id, "Пожалуйста, используйте кнопки. Напишите /start для перезапуска.")

def handle_callback(chat_id, callback_data, user_info):
    city = user_data.get(chat_id, {}).get("city", "Не указан")
    if callback_data == "mef_0.5":
        product, price = "меф 0.5 грамма", "800"
    elif callback_data == "mef_1":
        product, price = "меф 1 грамм", "1200"
    else:
        product, price = "меф 2 грамма", "1800"
    order_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    # Фейковая задержка
    send_message(chat_id, "⏳ Заказ создаётся, ждите...")
    time.sleep(2)
    send_message(chat_id, f"✅ Заказ создан!\n🎫 Ваш код заказа: `{order_code}`", reply_markup={"parse_mode": "Markdown"})
    send_message(chat_id, f"📞 Для получения клада напишите этот код админу:\n@vibemetaxyz\n\nУкажите код: `{order_code}`", reply_markup={"parse_mode": "Markdown"})
    # Отправка админу
    user_name = user_info.get("first_name", "") + (" " + user_info.get("last_name", "") if user_info.get("last_name") else "")
    send_order_to_admin(chat_id, user_name.strip() or str(chat_id), city, product, price, order_code)

def main():
    last_update_id = 0
    print("Бот запущен. Ожидание обновлений...")
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
            params = {"offset": last_update_id + 1, "timeout": 30}
            response = requests.get(url, params=params, timeout=35)
            if response.status_code != 200:
                time.sleep(5)
                continue
            updates = response.json().get("result", [])
            for update in updates:
                last_update_id = update["update_id"]
                if "message" in update:
                    msg = update["message"]
                    chat_id = msg["chat"]["id"]
                    text = msg.get("text", "")
                    user_info = msg.get("from", {})
                    handle_message(chat_id, text, user_info.get("first_name", ""))
                elif "callback_query" in update:
                    callback = update["callback_query"]
                    chat_id = callback["message"]["chat"]["id"]
                    data = callback["data"]
                    user_info = callback.get("from", {})
                    handle_callback(chat_id, data, user_info)
                    # Ответ на callback, чтобы убрать часики
                    requests.post(f"https://api.telegram.org/bot{TOKEN}/answerCallbackQuery", json={"callback_query_id": callback["id"]})
        except Exception as e:
            print(f"Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
