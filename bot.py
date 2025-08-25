import logging
import os
import random
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from aiogram.contrib.middlewares.logging import LoggingMiddleware
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv("BOT_TOKEN")
CHANNELS = os.getenv("CHANNEL_USERNAMES").split(",")
DB_PATH = os.getenv("DB_PATH", "bot.db")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN, parse_mode=types.ParseMode.HTML)
dp = Dispatcher(bot)
dp.middleware.setup(LoggingMiddleware())

# Простые ответы
horoscopes = [
    "Сегодня звёзды на твоей стороне ✨",
    "Лучше поспи подольше, чем работать 😂",
    "Тебя ждёт приятный сюрприз 🌙",
    "Будь осторожен с обещаниями! 🔮"
]

cards = [
    "🃏 Карта дня: Шут — новые возможности!",
    "👑 Карта дня: Император — будь уверен в себе!",
    "💔 Карта дня: Башня — жди неожиданностей!",
    "💖 Карта дня: Влюблённые — внимание к отношениям!"
]

advices = [
    "Не доверяй ретроградному Меркурию 😏",
    "Лучший гороскоп — это твой завтрак 🍳",
    "Сегодня идеальный день, чтобы заказать пиццу 🍕",
    "Веди себя как лев, даже если ты рак 🦀"
]

async def check_subscriptions(user_id):
    for channel in CHANNELS:
        try:
            member = await bot.get_chat_member(channel, user_id)
            if member.status in ["left", "kicked"]:
                return False
        except Exception:
            return False
    return True

@dp.message_handler(commands=["start"])
async def send_welcome(message: types.Message):
    if await check_subscriptions(message.from_user.id):
        await message.answer(
            "Привет 🌙✨! Я твой астробот 🔮\n"
            "Жми кнопку и узнай предсказание!",
            reply_markup=main_keyboard()
        )
    else:
        buttons = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            buttons.add(types.InlineKeyboardButton("Подписаться", url=f"https://t.me/{ch.replace('@','')}"))
        buttons.add(types.InlineKeyboardButton("✅ Проверить подписку", callback_data="check_subs"))
        await message.answer(
            "Привет 🌙✨! Я твой астробот 🔮\n"
            "Чтобы продолжить — подпишись на каналы ⬇️",
            reply_markup=buttons
        )

def main_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("🔮 Карта дня", "🌌 Гороскоп")
    kb.add("❤️ Совместимость", "🎡 Колесо судьбы")
    kb.add("😂 Совет от звёзд")
    return kb

@dp.callback_query_handler(lambda c: c.data == "check_subs")
async def process_callback_check(callback_query: types.CallbackQuery):
    if await check_subscriptions(callback_query.from_user.id):
        await callback_query.message.answer("Спасибо за подписку! ✨", reply_markup=main_keyboard())
    else:
        await callback_query.answer("Подпишись на каналы, чтобы продолжить!", show_alert=True)

@dp.message_handler(lambda message: message.text == "🌌 Гороскоп")
async def horoscope(message: types.Message):
    await message.answer(random.choice(horoscopes))

@dp.message_handler(lambda message: message.text == "🔮 Карта дня")
async def card(message: types.Message):
    await message.answer(random.choice(cards))

@dp.message_handler(lambda message: message.text == "😂 Совет от звёзд")
async def advice(message: types.Message):
    await message.answer(random.choice(advices))

@dp.message_handler(lambda message: message.text == "🎡 Колесо судьбы")
async def wheel(message: types.Message):
    await message.answer(f"🎡 Судьба решила: {random.randint(1,100)}% удачи сегодня!")

@dp.message_handler(lambda message: message.text == "❤️ Совместимость")
async def love(message: types.Message):
    await message.answer("Напиши имена двух людей (например: Анна и Иван):")

@dp.message_handler()
async def fallback(message: types.Message):
    if " и " in message.text:
        percent = random.randint(30, 100)
        await message.answer(f"❤️ Совместимость {message.text}: {percent}%")
    else:
        await message.answer("Выбери действие в меню ниже ⬇️", reply_markup=main_keyboard())

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
