import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import random

BOT_TOKEN = "PASTE_YOUR_TELEGRAM_BOT_TOKEN_HERE"
TMDB_API_KEY = "PASTE_YOUR_TMDB_API_KEY_HERE"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

TMDB_SEARCH_URL = "https://api.themoviedb.org/3/search/movie"
TMDB_DISCOVER_URL = "https://api.themoviedb.org/3/discover/movie"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

# ---------- КЛАВИАТУРЫ ----------

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 Топ сегодня", callback_data="top_today")],
        [InlineKeyboardButton(text="🎲 Случайный фильм", callback_data="random")],
        [InlineKeyboardButton(text="🎭 Жанры", callback_data="genres")]
    ])

# ---------- START ----------

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "🎬 Привет! Я помогу найти фильм и подскажу, где его посмотреть легально.\n\n"
        "⬇️ Выбери действие или просто напиши название фильма",
        reply_markup=main_menu()
    )

# ---------- ПОИСК ФИЛЬМА ----------

@dp.message()
async def search_movie(message: types.Message):
    query = message.text
    params = {
        "api_key": TMDB_API_KEY,
        "query": query,
        "language": "ru-RU"
    }

    response = requests.get(TMDB_SEARCH_URL, params=params).json()

    if not response.get("results"):
        await message.answer("❌ Фильм не найден")
        return

    await send_movie(message, response["results"][0])

# ---------- CALLBACKS ----------

@dp.callback_query()
async def callbacks(call: types.CallbackQuery):
    if call.data == "top_today":
        params = {
            "api_key": TMDB_API_KEY,
            "language": "ru-RU",
            "sort_by": "popularity.desc"
        }
        data = requests.get(TMDB_DISCOVER_URL, params=params).json()
        movie = random.choice(data.get("results", []))
        if movie:
            await send_movie(call.message, movie)

    elif call.data == "random":
        params = {
            "api_key": TMDB_API_KEY,
            "language": "ru-RU",
            "sort_by": "vote_average.desc",
            "vote_count.gte": 500
        }
        data = requests.get(TMDB_DISCOVER_URL, params=params).json()
        movie = random.choice(data.get("results", []))
        if movie:
            await send_movie(call.message, movie)

    elif call.data == "back":
        await call.message.answer(
            "⬇️ Выбери действие:",
            reply_markup=main_menu()
        )

    elif call.data == "genres":
        await call.message.answer(
            "🎭 Жанры будут добавлены в следующей версии 😉",
            reply_markup=main_menu()
        )

    await call.answer()

# ---------- ОТПРАВКА ФИЛЬМА ----------

async def send_movie(message, movie):
    title = movie.get("title")
    overview = movie.get("overview", "Описание отсутствует")
    rating = movie.get("vote_average")
    poster = movie.get("poster_path")

    text = f"🎥 <b>{title}</b>\n\n⭐ Рейтинг: {rating}\n\n{overview}"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Смотреть легально", url=f"https://www.justwatch.com/ru/поиск?q={title}")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back")]
    ])

    if poster:
        await message.answer_photo(
            photo=TMDB_IMG + poster,
            caption=text,
            parse_mode="HTML",
            reply_markup=keyboard
        )
    else:
        await message.answer(text, parse_mode="HTML", reply_markup=keyboard)

# ---------- RUN ----------

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
