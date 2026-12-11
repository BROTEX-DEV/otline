import os
from balethon import Client

TOKEN = os.getenv("BALE_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if not TOKEN or not ADMIN_ID:
    raise RuntimeError("Set BALE_BOT_TOKEN and ADMIN_ID environment variables.")

ADMIN_ID = int(ADMIN_ID)
bot = Client(TOKEN)


@bot.on_message()
async def handle_message(message):
    user_id = int(message.author.id)
    text = (message.text or "").strip()

    if user_id != ADMIN_ID:
        return

    if not text.startswith("/send "):
        await message.reply(
            "فرمت ارسال:\n/send شناسه_کاربر متن_پیام"
        )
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

    try:
        await bot.send_message(target_id, body)
        await message.reply("پیام ارسال شد.")
    except Exception as error:
        await message.reply(
            "ارسال ناموفق بود. ممکن است کاربر قبلاً با ربات گفتگو نکرده "
            "باشد یا دریافت پیام از ربات را بسته باشد."
        )


if __name__ == "__main__":
    bot.run()
