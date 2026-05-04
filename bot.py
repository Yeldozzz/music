from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

from config import BOT_TOKEN
from api import search_music


PER_PAGE = 5


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я Music Finder Bot 🎵\n\n"
        "Напиши название песни или имя исполнителя.\n"
        "Например:\n"
        "Adele\n"
        "Believer\n"
        "The Weeknd"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Как пользоваться ботом:\n"
        "1. Напиши название песни или исполнителя\n"
        "2. Бот найдет до 20 треков\n"
        "3. Результаты показываются страницами\n"
        "4. Нажми 🎧 номер трека, чтобы получить preview как аудио"
    )


def format_page(tracks, page, query):
    start = page * PER_PAGE
    end = start + PER_PAGE
    page_tracks = tracks[start:end]

    total_pages = (len(tracks) + PER_PAGE - 1) // PER_PAGE

    text = f"🎵 Результаты по запросу: {query}\n"
    text += f"📄 Страница {page + 1}/{total_pages}\n\n"

    for i, track in enumerate(page_tracks, start=start + 1):
        text += (
            f"{i}. {track['track']} — {track['artist']}\n"
            f"   💿 Альбом: {track['album']}\n"
            f"   📅 Год: {track['year']}\n\n"
        )

    text += "Нажми 🎧 номер трека, чтобы получить preview-аудио."

    return text


def get_keyboard(tracks, page):
    start = page * PER_PAGE
    end = min(start + PER_PAGE, len(tracks))
    total_pages = (len(tracks) + PER_PAGE - 1) // PER_PAGE

    buttons = []

    preview_buttons = []
    for i in range(start, end):
        preview_buttons.append(
            InlineKeyboardButton(
                f"🎧 {i + 1}",
                callback_data=f"audio_{i}"
            )
        )

    if preview_buttons:
        buttons.append(preview_buttons)

    nav_buttons = []

    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton("⬅️ Назад", callback_data="prev_page")
        )

    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton("➡️ Далее", callback_data="next_page")
        )

    if nav_buttons:
        buttons.append(nav_buttons)

    return InlineKeyboardMarkup(buttons)


async def send_page(update: Update, context: ContextTypes.DEFAULT_TYPE, page: int):
    tracks = context.user_data.get("tracks", [])
    query = context.user_data.get("query", "")

    if not tracks:
        await update.message.reply_text("Нәтижелер табылмады.")
        return

    context.user_data["page"] = page

    text = format_page(tracks, page, query)
    keyboard = get_keyboard(tracks, page)

    first_track_index = page * PER_PAGE
    image = tracks[first_track_index].get("image", "")

    if image:
        await update.message.reply_photo(
            photo=image,
            caption=text,
            reply_markup=keyboard
        )
    else:
        await update.message.reply_text(
            text,
            reply_markup=keyboard
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()

    if len(query) < 2:
        await update.message.reply_text(
            "Введите более понятный запрос.\nНапример: Adele"
        )
        return

    tracks = search_music(query, limit=20)

    if tracks is None:
        await update.message.reply_text(
            "Ошибка при обращении к музыкальному API. Попробуйте позже."
        )
        return

    if not tracks:
        await update.message.reply_text(
            "По вашему запросу ничего не найдено."
        )
        return

    context.user_data["tracks"] = tracks
    context.user_data["query"] = query
    context.user_data["page"] = 0

    await send_page(update, context, 0)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    callback = update.callback_query
    await callback.answer()

    tracks = context.user_data.get("tracks", [])
    page = context.user_data.get("page", 0)
    query = context.user_data.get("query", "")

    if not tracks:
        await callback.message.reply_text("Нәтижелер табылмады.")
        return

    if callback.data == "next_page":
        page += 1
        context.user_data["page"] = page

        text = format_page(tracks, page, query)
        keyboard = get_keyboard(tracks, page)

        first_track_index = page * PER_PAGE
        image = tracks[first_track_index].get("image", "")

        await callback.message.delete()

        if image:
            await callback.message.chat.send_photo(
                photo=image,
                caption=text,
                reply_markup=keyboard
            )
        else:
            await callback.message.chat.send_message(
                text=text,
                reply_markup=keyboard
            )

    elif callback.data == "prev_page":
        page -= 1
        context.user_data["page"] = page

        text = format_page(tracks, page, query)
        keyboard = get_keyboard(tracks, page)

        first_track_index = page * PER_PAGE
        image = tracks[first_track_index].get("image", "")

        await callback.message.delete()

        if image:
            await callback.message.chat.send_photo(
                photo=image,
                caption=text,
                reply_markup=keyboard
            )
        else:
            await callback.message.chat.send_message(
                text=text,
                reply_markup=keyboard
            )

    elif callback.data.startswith("audio_"):
        index = int(callback.data.split("_")[1])
        track = tracks[index]

        if not track["preview"]:
            await callback.message.reply_text("Бұл тректе preview жоқ.")
            return

        caption = (
            f"🎧 {track['artist']} — {track['track']}\n"
            f"💿 Альбом: {track['album']}\n"
            f"📅 Год: {track['year']}"
        )

        await callback.message.chat.send_audio(
            audio=track["preview"],
            title=track["track"],
            performer=track["artist"],
            caption=caption,
            filename=f"{track['artist']} - {track['track']}.m4a",
            duration=30
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("Музыкальный бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()