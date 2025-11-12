from telegram import Update
from telegram.ext import ContextTypes
from PIL import Image
import tempfile

async def sticker_maker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = await update.message.photo[-1].get_file()
    file_path = tempfile.mktemp(suffix=".jpg")
    await photo.download_to_drive(file_path)

    img = Image.open(file_path).convert("RGBA")
    sticker_path = tempfile.mktemp(suffix=".webp")
    img.save(sticker_path, "WEBP")

    await update.message.reply_sticker(sticker=open(sticker_path, "rb"))
    await update.message.reply_text("✅ Stiker berhasil dibuat!")
