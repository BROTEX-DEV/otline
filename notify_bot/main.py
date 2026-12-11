import os
import sqlite3
from balethon import Client

TOKEN = os.getenv("BALE_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if not TOKEN or not ADMIN_ID:
    raise RuntimeError("Set BALE_BOT_TOKEN and ADMIN_ID environment variables.")

ADMIN_ID = int(ADMIN_ID)
bot = Client(TOKEN)
DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS subscribers (
                user_id INTEGER PRIMARY KEY,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)


def is_subscribed(user_id):
    with sqlite3.connect(DB_PATH) as db:
        row = db.execute(
            "SELECT active FROM subscribers WHERE user_id = ?", (user_id,)
        ).fetchone()
    return bool(row and row[0])


@bot.on_message()
async def handle_message(message):
    user_id = int(message.author.id)
    text = (message.text or "").strip()

    if text == "/start":
        with sqlite3.connect(DB_PATH) as db:
            db.execute(
                "INSERT INTO subscribers(user_id, active) VALUES(?, 1) "
                "ON CONFLICT(user_id) DO UPDATE SET active = 1",
                (user_id,),
            )
        await message.reply(
            "عضویت شما فعال شد. برای توقف دریافت پیام‌ها /stop را بفرستید."
        )
        return

    if text == "/stop":
        with sqlite3.connect(DB_PATH) as db:
            db.execute(
                "UPDATE subscribers SET active = 0 WHERE user_id = ?", (user_id,)
            )
        await message.reply("دریافت پیام از این ربات برای شما متوقف شد.")
        return

    if text.startswith("/send "):
        if user_id != ADMIN_ID:
            await message.reply("این دستور فقط برای مدیر فعال است.")
            return

        parts = text.split(maxsplit=2)
        if len(parts) != 3:
            await message.reply("فرمت: /send شناسه_کاربر متن_پیام")
            return

        try:
            target_id = int(parts[1])
        except ValueError:
            await message.reply("شناسه کاربر باید عددی باشد.")
            return

        body = parts[2].strip()
        if not body:
            await message.reply("متن پیام خالی است.")
            return

        if not is_subscribed(target_id):
            await message.reply(
                "این کاربر هنوز ربات را /start نکرده یا دریافت پیام را متوقف کرده است."
            )
            return

        try:
            await bot.send_message(target_id, body)
            await message.reply("پیام با موفقیت ارسال شد.")
        except Exception:
            await message.reply("ارسال انجام نشد؛ دسترسی دریافت پیام کاربر را بررسی کن.")
        return

    if user_id == ADMIN_ID:
        await message.reply(
            "دستورها:\n/start و /stop برای عضویت کاربران\n"
            "/send شناسه_کاربر متن_پیام برای ارسال یک پیام به کاربر عضو"
        )


if __name__ == "__main__":
    init_db()
    bot.run()
