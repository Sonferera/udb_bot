# handlers/lookup.py
import aiohttp
from telegram import Update
from telegram.ext import ContextTypes

async def phone_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if not text.isdigit() or not text.startswith("62"):
        await update.message.reply_text(
            "⚠️ Format nomor tidak valid.\nGunakan format: <code>62xxxxxxxxxx</code> tanpa tanda +",
            parse_mode="HTML"
        )
        return

    url = f"http://monitor.t-srn.com/API/lookup.php?nomer={text}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as resp:
                if resp.status != 200:
                    await update.message.reply_text("❌ Data tidak ditemukan.")
                    return

                data = await resp.json()

        nama = data.get("nama", "Tidak diketahui")
        nik = data.get("nik", "-")
        kelamin = data.get("kelamin", "-")
        kecamatan = data.get("kecamatan", "-")
        kotakab = data.get("kotakab", "-")
        lahir = data.get("lahir", "-")
        provider = data.get("provider", "-")
        provinsi = data.get("provinsi", "-")
        reg_date = data.get("reg_date", "-")
        uniq = data.get("uniqcode", "-")

        hasil = (
            f"📞 <b>HASIL PHONE LOOKUP</b>\n\n"
            f"👤 <b>Nama:</b> {nama}\n"
            f"🆔 <b>NIK:</b> <code>{nik}</code>\n"
            f"📱 <b>Nomor:</b> <code>{text}</code>\n"
            f"🚻 <b>Kelamin:</b> {kelamin}\n"
            f"🏘️ <b>Kecamatan:</b> {kecamatan}\n"
            f"🏙️ <b>Kota/Kab:</b> {kotakab}\n"
            f"📅 <b>Tanggal Lahir:</b> {lahir}\n"
            f"📶 <b>Provider:</b> {provider}\n"
            f"📍 <b>Provinsi:</b> {provinsi}\n"
            f"🕓 <b>Tanggal Registrasi:</b> {reg_date}\n"
            f"🔢 <b>UniqCode:</b> {uniq}\n\n"
            f"✅ <i>Data berhasil di temukan.</i>"
        )

        await update.message.reply_text(hasil, parse_mode="HTML")

    except Exception as e:
        await update.message.reply_text(f"❌ Terjadi kesalahan: <code>{e}</code>", parse_mode="HTML")
