from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

from config import BOT_TOKEN
from api import search_music


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот для поиска музыки.\n"
        "Отправь название песни или имя исполнителя.\n"
        "Например:\n"
        "Adele\n"
        "или\n"
        "Believer"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Как пользоваться ботом:\n"
        "1. Напишите название песни или исполнителя\n"
        "2. Бот найдет несколько треков\n\n"
        "Примеры:\n"
        "The Weeknd\n"
        "Believer\n"
        "Shape of You"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()

    if len(query) < 2:
        await update.message.reply_text(
            "Введите более понятный запрос.\nНапример: Adele"
        )
        return

    tracks = search_music(query, limit=5)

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

    response_lines = [f"Результаты по запросу: {query}\n"]

    for index, track in enumerate(tracks, start=1):
        line = (
            f"{index}. {track['track']} — {track['artist']}\n"
            f"   Альбом: {track['album']}\n"
            f"   Год: {track['year']}"
        )

        if track["preview"]:
            line += f"\n   Preview: {track['preview']}"

        response_lines.append(line)

    response_text = "\n\n".join(response_lines)

    await update.message.reply_text(response_text)


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Музыкальный бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()