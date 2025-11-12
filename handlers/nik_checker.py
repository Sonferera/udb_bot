# handlers/nik_checker.py
import aiohttp
from telegram import Update
from telegram.ext import ContextTypes

async def nik_checker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if not text.isdigit() or len(text) != 16:
        await update.message.reply_text(
            "⚠️ Format NIK tidak valid.\nPastikan terdiri dari 16 digit angka.",
            parse_mode="HTML"
        )
        return

    url = f"http://monitor.t-srn.com/API/nik.php?nik={text}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as resp:
                if resp.status != 200:
                    await update.message.reply_text("❌ Gagal menghubungi server NIK Lookup.")
                    return

                response = await resp.json()

        if "data" not in response or not response.get("status") == "success":
            await update.message.reply_text("❌ NIK tidak ditemukan atau format salah.")
            return

        data = response["data"]
        tambahan = data.get("tambahan", {})

        kelamin = data.get("kelamin", "-")
        lahir = data.get("lahir", "-")
        provinsi = data.get("provinsi", "-")
        kotakab = data.get("kotakab", "-")
        kecamatan = data.get("kecamatan", "-")
        alamat = data.get("alamat", "-")
        uniq = data.get("uniqcode", "-")

        kodepos = tambahan.get("kodepos", "-")
        usia = tambahan.get("usia", "-")
        ultah = tambahan.get("ultah", "-")
        zodiak = tambahan.get("zodiak", "-")
        pasaran = tambahan.get("pasaran", "-")

        latitude = data.get("latitude", "-")
        longitude = data.get("longitude", "-")
        elevation = data.get("elevation", "-")
        timezone = data.get("timezone", "-")

        hasil = (
            f"🪪 <b>HASIL CEK NIK</b>\n\n"
            f"🆔 <b>NIK:</b> <code>{text}</code>\n"
            f"🚻 <b>Jenis Kelamin:</b> {kelamin}\n"
            f"📅 <b>Tanggal Lahir:</b> {lahir}\n"
            f"🧭 <b>Provinsi:</b> {provinsi}\n"
            f"🏙️ <b>Kota/Kab:</b> {kotakab}\n"
            f"🏘️ <b>Kecamatan:</b> {kecamatan}\n"
            f"🏠 <b>Alamat:</b> {alamat}\n"
            f"🏷️ <b>Kode Pos:</b> {kodepos}\n"
            f"📶 <b>UniqCode:</b> {uniq}\n"
            f"🪐 <b>Zodiak:</b> {zodiak}\n"
            f"🎂 <b>Usia:</b> {usia}\n"
            f"🎉 <b>Ulang Tahun:</b> {ultah}\n"
            f"📆 <b>Pasaran:</b> {pasaran}\n\n"
            f"🌎 <b>Koordinat:</b> {latitude}, {longitude}\n"
            f"📏 <b>Ketinggian:</b> {elevation} m\n"
            f"🕓 <b>Zona Waktu:</b> {timezone}\n\n"
            f"✅ <i>Data berhasil ditemukan.</i>"
        )

        await update.message.reply_text(hasil, parse_mode="HTML")

    except Exception as e:
        await update.message.reply_text(
            f"❌ Terjadi kesalahan: <code>{e}</code>", parse_mode="HTML"
        )
