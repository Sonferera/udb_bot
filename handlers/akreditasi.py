# handlers/akreditasi.py
import aiohttp
from telegram import Update
from telegram.ext import ContextTypes

async def cek_akreditasi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text:
        await update.message.reply_text(
            "⚠️ Masukkan nama kampus yang ingin dicek.\n\nContoh:\n<code>Universitas Duta Bangsa Surakarta</code>",
            parse_mode="HTML"
        )
        return

    # API endpoint
    url = f"https://api.saskra.com/api/checker/cek-akreditasi-kampus?kampus={text}&apikey=SASKRA-ADMIN-KEY"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=15) as resp:
                if resp.status != 200:
                    await update.message.reply_text("❌ Gagal menghubungi server API.")
                    return
                data = await resp.json()

        if not data.get("success") or not data.get("data"):
            await update.message.reply_text("⚠️ Kampus tidak ditemukan dalam database akreditasi.")
            return

        kampus = data["data"][0]
        nama = kampus.get("Perguruan Tinggi", "-")
        peringkat = kampus.get("Peringkat", "-")
        nosk = kampus.get("No. SK", "-")
        tahuns = kampus.get("Tahun SK", "-")
        wilayah = kampus.get("Wilayah", "-")
        kedaluwarsa = kampus.get("Tanggal Kedaluarsa", "-")
        status = kampus.get("Status Kedaluarsa", "-")

        badge = {
            "Unggul": "🟩",
            "Baik Sekali": "🟨",
            "Baik": "🟦",
            "Tidak Terakreditasi": "🟥"
        }.get(peringkat, "⬜")

        text_result = (
            f"{badge} <b>HASIL CEK AKREDITASI</b>\n\n"
            f"🏫 <b>Perguruan Tinggi:</b> {nama}\n"
            f"📊 <b>Peringkat:</b> {peringkat}\n"
            f"🗂️ <b>No. SK:</b> {nosk}\n"
            f"📆 <b>Tahun SK:</b> {tahuns}\n"
            f"🌏 <b>Wilayah:</b> {wilayah}\n"
            f"📅 <b>Tanggal Kedaluwarsa:</b> {kedaluwarsa}\n"
            f"⏱️ <b>Status:</b> {status}\n"
            f"\n<i>Data valid!.</i>"
        )

        await update.message.reply_text(text_result, parse_mode="HTML")

    except Exception as e:
        await update.message.reply_text(
            f"❌ Terjadi kesalahan saat memproses data:\n<code>{e}</code>",
            parse_mode="HTML"
        )
