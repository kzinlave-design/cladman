# elderly_hiderman.py
import asyncio
import random
import string
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# ===== КОНФИГ =====
BOT_TOKEN = "8902723565:AAHoxVpPtcpawp1BSMfiGzRnsmpQp69PjKY"  # Замените на токен вашего бота
ADMIN_ID = "6383778253"          # Админ получает заказы в этом юзернейме (или можно числовой ID)
# =================

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Список городов РФ (для примера, можно расширить до всех населённых пунктов)
CITIES = [
    "Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург", "Казань", "Нижний Новгород",
    "Челябинск", "Омск", "Самара", "Ростов-на-Дону", "Уфа", "Красноярск", "Пермь", "Воронеж",
    "Волгоград", "Краснодар", "Саратов", "Тюмень", "Тольятти", "Ижевск", "Барнаул", "Ульяновск",
    "Иркутск", "Хабаровск", "Ярославль", "Владивосток", "Махачкала", "Томск", "Оренбург",
    "Кемерово", "Новокузнецк", "Рязань", "Астрахань", "Набережные Челны", "Пенза", "Липецк",
    "Киров", "Тула", "Чебоксары", "Калининград", "Курск", "Улан-Удэ", "Ставрополь", "Магнитогорск",
    "Сочи", "Белгород", "Нижний Тагил", "Владимир", "Архангельск", "Чита", "Смоленск", "Севастополь",
    "Волжский", "Саранск", "Якутск", "Грозный", "Тамбов", "Стерлитамак", "Петрозаводск", "Кострома",
    "Новороссийск", "Йошкар-Ола", "Братск", "Дзержинск", "Шахты", "Орёл", "Энгельс", "Бийск",
    "Нижневартовск", "Псков", "Мурманск", "Балашиха", "Химки", "Подольск", "Великий Новгород",
    "Королёв", "Сургут", "Мытищи", "Люберцы", "Калуга", "Нальчик", "Таганрог", "Петропавловск-Камчатский",
    "Комсомольск-на-Амуре", "Череповец", "Вологда", "Владикавказ", "Йошкар-Ола", "Сыктывкар",
    "Курган", "Магнитогорск", "Брянск", "Иваново", "Коломна", "Новочебоксарск", "Серпухов",
    "Одинцово", "Зеленоград", "Салават", "Каменск-Уральский", "Новошахтинск", "Елец", "Миасс",
    "Пятигорск", "Кисловодск", "Копейск", "Новочеркасск", "Красногорск", "Железнодорожный", "Реутов"
]

class OrderForm(StatesGroup):
    waiting_city = State()
    waiting_product = State()

def get_city_keyboard():
    # Разбиваем на несколько строк
    buttons = [[KeyboardButton(text=city) for city in CITIES[i:i+3]] for i in range(0, len(CITIES), 3)]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

def get_product_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧊 меф 0.5г - 800₽", callback_data="mef_0.5")],
        [InlineKeyboardButton(text="🧊 меф 1г - 1200₽", callback_data="mef_1")],
        [InlineKeyboardButton(text="🧊 меф 2г - 1800₽", callback_data="mef_2")]
    ])
    return keyboard

async def send_order_to_admin(user_id, user_name, city, product_name, price, order_code):
    # Отправка админу @vibemetaxyz (через юзернейм, но бот должен уметь слать по юзернейму)
    try:
        admin_user = await bot.get_chat(ADMIN_ID)  # ADMIN_ID = "vibemetaxyz"
        text = (f"📦 НОВЫЙ ЗАКАЗ\n"
                f"👤 Пользователь: {user_name} (ID: {user_id})\n"
                f"📍 Город: {city}\n"
                f"📦 Товар: {product_name}\n"
                f"💰 Цена: {price}₽\n"
                f"🎫 Код заказа: {order_code}\n"
                f"Статус: ожидает подтверждения")
        await bot.send_message(admin_user.id, text)
    except Exception as e:
        # Если юзернейм не работает, можно заменить на числовой ID админа
        print(f"Не удалось отправить админу: {e}")

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer("🏚️ Приветствую, кладоискатель!\nВыберите ваш город/посёлок/деревню в РФ:", reply_markup=get_city_keyboard())
    await state.set_state(OrderForm.waiting_city)

@dp.message(OrderForm.waiting_city)
async def process_city(message: types.Message, state: FSMContext):
    city = message.text.strip()
    if city not in CITIES:
        # Если города нет в списке, но всё равно примем
        await state.update_data(city=city)
    else:
        await state.update_data(city=city)
    await message.answer(f"✅ Найдено 8000 кладов по вашему запросу!\n\nВыберите позицию:", reply_markup=get_product_keyboard())
    await state.set_state(OrderForm.waiting_product)

@dp.callback_query(OrderForm.waiting_product)
async def process_product(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    city = data.get("city")
    user_id = callback.from_user.id
    user_name = callback.from_user.full_name

    if callback.data == "mef_0.5":
        product = "меф 0.5 грамма"
        price = "800"
    elif callback.data == "mef_1":
        product = "меф 1 грамм"
        price = "1200"
    elif callback.data == "mef_2":
        product = "меф 2 грамма"
        price = "1800"
    else:
        await callback.answer("Ошибка")
        return

    # Генерация случайного кода заказа
    order_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

    await callback.message.answer(f"⏳ Заказ создается, ждите...")
    await asyncio.sleep(2)  # фейковая задержка
    await callback.message.answer(f"✅ Заказ создан!\n🎫 Ваш код заказа: `{order_code}`", parse_mode="Markdown")
    await callback.message.answer(f"📞 Для получения клада напишите этот код админу:\n@vibemetaxyz\n\nУкажите код: `{order_code}`", parse_mode="Markdown")

    # Отправка админу
    await send_order_to_admin(user_id, user_name, city, product, price, order_code)

    await state.clear()
    await callback.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())