import aiohttp
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
)
from telegram.ext import ContextTypes

API_URL = "https://api.saskra.com/api/game/tebakgambar?apikey=SASKRA-ADMIN-KEY"

def get_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💡 Lihat Jawaban", callback_data="lihat_jawaban_tebak"),
            InlineKeyboardButton("🔁 Soal Baru", callback_data="soal_baru_tebak")
        ],
        [
            InlineKeyboardButton("🏠 Kembali ke Menu Utama", callback_data="menu_main")
        ]
    ])

async def tebak_gambar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(API_URL, timeout=10) as resp:
                if resp.status != 200:
                    await update.message.reply_text("❌ Gagal mengambil soal dari server.")
                    return
                data = await resp.json()

        result = data.get("result", {})
        if not result:
            await update.message.reply_text("⚠️ Tidak ada soal ditemukan.")
            return

        img_url = result.get("img")
        jawaban = result.get("jawaban", "Tidak diketahui").upper()
        deskripsi = result.get("deskripsi", "-")
        index = result.get("index", "-")

        context.user_data["jawaban_tebakgambar"] = jawaban

        caption = (
            f"🧩 <b>Tebak Gambar #{index}</b>\n\n"
            f"<i>{deskripsi}</i>\n\n"
            "Ketik jawabanmu di bawah 👇"
        )

        msg = await update.message.reply_photo(
            photo=img_url,
            caption=caption,
            parse_mode="HTML",
            reply_markup=get_keyboard()
        )

        context.user_data["last_tebakgambar_message_id"] = msg.message_id
        context.user_data["last_tebakgambar_chat_id"] = msg.chat_id

    except Exception as e:
        await update.message.reply_text(f"❌ Error: <code>{e}</code>", parse_mode="HTML")

async def lihat_jawaban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tampilkan jawaban soal aktif."""
    query = update.callback_query
    await query.answer()

    jawaban = context.user_data.get("jawaban_tebakgambar")
    if not jawaban:
        await query.edit_message_caption(
            caption="⚠️ Tidak ada soal aktif.\nGunakan /tebakgambar untuk mulai lagi.",
            parse_mode="HTML"
        )
        return

    caption = f"✅ <b>Jawaban:</b> <code>{jawaban}</code>\n\nKetik /tebakgambar untuk soal berikutnya 🎯"
    try:
        await query.edit_message_caption(
            caption=caption,
            parse_mode="HTML",
            reply_markup=get_keyboard()
        )
    except Exception as e:
        await query.message.reply_text(f"❌ Tidak bisa tampilkan jawaban: {e}")

async def soal_baru(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ganti ke soal baru."""
    query = update.callback_query
    await query.answer("🔄 Mengambil soal baru...")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(API_URL, timeout=10) as resp:
                if resp.status != 200:
                    await query.edit_message_caption(
                        caption="❌ Gagal mengambil soal baru.",
                        parse_mode="HTML"
                    )
                    return
                data = await resp.json()

        result = data.get("result", {})
        img_url = result.get("img")
        jawaban = result.get("jawaban", "Tidak diketahui").upper()
        deskripsi = result.get("deskripsi", "-")
        index = result.get("index", "-")

        context.user_data["jawaban_tebakgambar"] = jawaban

        caption = (
            f"🧩 <b>Tebak Gambar #{index}</b>\n\n"
            f"<i>{deskripsi}</i>\n\n"
            "Ketik jawabanmu di bawah 👇"
        )

        await query.edit_message_media(
            media=InputMediaPhoto(media=img_url, caption=caption, parse_mode="HTML"),
            reply_markup=get_keyboard()
        )

        context.user_data["last_tebakgambar_message_id"] = query.message.message_id
        context.user_data["last_tebakgambar_chat_id"] = query.message.chat_id

    except Exception as e:
        await query.message.reply_text(f"❌ Error saat mengambil soal baru:\n<code>{e}</code>", parse_mode="HTML")
