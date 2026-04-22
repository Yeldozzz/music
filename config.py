import os
from dotenv import load_dotenv

load_dotenv(".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")

print("Токен загружен:", BOT_TOKEN)

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в .env файле")