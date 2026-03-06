from dotenv import load_dotenv
load_dotenv()

import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL") or os.getenv("WEBHOOK_URL")
PORTFOLIO_URL = os.getenv("PORTFOLIO_URL", "")

if not BOT_TOKEN:
    raise ValueError("Ошибка: BOT_TOKEN не задан!")
if not WEBHOOK_URL:
    raise ValueError("Ошибка: WEBHOOK_URL не задан!")
if not WEBHOOK_SECRET:
    raise ValueError("Ошибка: WEBHOOK_SECRET не задан!")

WEBHOOK_PATH = "/webhook"
PORT = int(os.getenv("PORT", "8080"))

WELCOME_TEXT = "Привет! 👋 Я помогу записаться к мастеру.\nВыбери что тебя интересует:"
PRICES_TEXT = (
    "💅 Прайс-лист:\n\n"
    "• Коррекция бровей — 1500 руб (60 мин)\n"
    "• Ламинирование — 2500 руб (90 мин)\n"
    "• Окрашивание — 1200 руб (45 мин)"
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Записаться")],
            [KeyboardButton(text="💰 Прайс"), KeyboardButton(text="📸 Портфолио")],
            [KeyboardButton(text="📞 Связаться с мастером")]
        ],
        resize_keyboard=True
    )

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(WELCOME_TEXT, reply_markup=main_menu())

@dp.message(lambda m: m.text == "💰 Прайс")
async def prices(message: types.Message):
    await message.answer(PRICES_TEXT)

@dp.message(lambda m: m.text == "📸 Портфолио")
async def portfolio(message: types.Message):
    await message.answer(f"📸 Примеры работ мастера:\n{PORTFOLIO_URL}")

@dp.message(lambda m: m.text == "📞 Связаться с мастером")
async def contact(message: types.Message):
    await message.answer("Напишите нам напрямую: @beauty_booking_dem_bot")

@dp.message(lambda m: m.text == "📅 Записаться")
async def booking(message: types.Message):
    await message.answer(
        "Напишите в одном сообщении:\n\n"
        "1️⃣ Ваше имя\n"
        "2️⃣ Желаемую услугу\n"
        "3️⃣ Удобный день и время\n\n"
        "Мастер свяжется с вами в течение часа ✅"
    )

@dp.message(lambda m: m.text not in [
    "📅 Записаться", "💰 Прайс", "📸 Портфолио", "📞 Связаться с мастером"
])
async def forward_to_master(message: types.Message):
    if ADMIN_ID and message.from_user.id != ADMIN_ID:
        client_info = (
            f"📩 Новая заявка на запись!\n\n"
            f"👤 Клиент: {message.from_user.full_name}\n"
            f"📱 Username: @{message.from_user.username or 'нет'}\n"
            f"💬 Сообщение: {message.text}"
        )
        await bot.send_message(ADMIN_ID, client_info)
        await message.answer(
            "✅ Ваша заявка принята!\n"
            "Мастер свяжется с вами в ближайшее время."
        )

async def on_startup(app):
    await bot.set_webhook(
        url=f"{WEBHOOK_URL}{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET
    )
    print(f"Webhook установлен: {WEBHOOK_URL}{WEBHOOK_PATH}")

async def on_shutdown(app):
    await bot.delete_webhook()

def main():
    app = web.Application()
    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)
    SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=WEBHOOK_SECRET
    ).register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)
    web.run_app(app, host="0.0.0.0", port=PORT)

if __name__ == "__main__":
    main()