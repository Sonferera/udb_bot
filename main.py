import json, asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

from handlers.downloader import downloader
from handlers.sticker import sticker_maker
from handlers.converter import convert_file
from handlers.tulis import tulis_writer
from handlers.ai_chat import ai_chat
from handlers.lookup import phone_lookup
from handlers.nik_checker import nik_checker
from handlers.akreditasi import cek_akreditasi
from handlers.tebakgambar import tebak_gambar, lihat_jawaban, soal_baru

with open("config.json") as f:
    CONFIG = json.load(f)

BOT_TOKEN = CONFIG["BOT_TOKEN"]
app = (
    ApplicationBuilder()
    .token(BOT_TOKEN)
    .connect_timeout(60)
    .read_timeout(120)
    .write_timeout(120)
    .build()
)
app.bot_data["GEMINI_API_KEY"] = CONFIG["GEMINI_API_KEY"]

def get_main_menu():
    keyboard = [
        [
            InlineKeyboardButton("🎬 Downloader", callback_data="menu_downloader"),
            InlineKeyboardButton("🖼️ Sticker Maker", callback_data="menu_sticker"),
        ],
        [
            InlineKeyboardButton("🤖 AI Chat", callback_data="menu_ai"),
            InlineKeyboardButton("📄 Converter", callback_data="menu_converter"),
        ],
        [
            InlineKeyboardButton("📝 Bot Tulis", callback_data="menu_tulis"),
            InlineKeyboardButton("📞 Phone Lookup", callback_data="menu_lookup"),
        ],
        [
            InlineKeyboardButton("🪪 NIK Checker", callback_data="menu_nik"),
            InlineKeyboardButton("🎓 Akreditasi Kampus", callback_data="menu_akreditasi"),
        ],
        [
            InlineKeyboardButton("🧩 Tebak Gambar", callback_data="menu_tebakgambar"),
        ],
        [
            InlineKeyboardButton("ℹ️ Tentang Bot", callback_data="menu_info"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 <b>Selamat datang di <u>UDBTech_Bot</u></b>\n\n"
        "✨ Bot multifungsi untuk kebutuhan digital kamu.\n\n"
        "🔹 <b>Fitur Utama:</b>\n"
        "🎬 Downloader\n"
        "🖼️ Sticker Maker\n"
        "🤖 AI Chat (Gemini)\n"
        "📄 Converter\n"
        "📝 Bot Tulis\n"
        "📞 Phone Lookup\n"
        "🪪 NIK Checker\n"
        "🎓 Akreditasi Kampus\n"
        "🧩 Tebak Gambar Game\n\n"
        "🚀 <i>UDBTech — Smart Automation, Made Simple.</i>"
    )
    await update.message.reply_text(text, reply_markup=get_main_menu(), parse_mode="HTML")

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    context.user_data["mode"] = None

    back_button = InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Kembali ke Menu Utama", callback_data="menu_main")]]
    )

    menu_texts = {
        "menu_downloader": ("🎬 <b>Downloader Aktif!</b>\nKirim link YouTube, TikTok, atau Instagram.", "downloader"),
        "menu_sticker": ("🖼️ <b>Sticker Maker Aktif!</b>\nKirim gambar untuk dijadikan stiker.", "sticker"),
        "menu_ai": ("🤖 <b>AI Chat Aktif!</b>\nKetik pesan untuk mulai ngobrol dengan Gemini AI.", "ai_chatting"),
        "menu_converter": ("📄 <b>Converter Aktif!</b>\nKirim file .pdf atau .docx untuk dikonversi otomatis.", "converter"),
        "menu_tulis": ("📝 <b>Bot Tulis Aktif!</b>\nKirim teks atau file .txt untuk dijadikan tulisan tangan.", "tulis"),
        "menu_lookup": ("📞 <b>Phone Lookup Aktif!</b>\nKirim nomor HP (format: 62xxxxxxxxxx).", "lookup"),
        "menu_nik": ("🪪 <b>NIK Checker Aktif!</b>\nKirim 16 digit NIK untuk melihat data penduduk.", "nik"),
        "menu_akreditasi": ("🎓 <b>Cek Akreditasi Kampus Aktif!</b>\nKirim nama kampus, contoh:\n<code>Universitas Duta Bangsa Surakarta</code>", "akreditasi"),
        "menu_tebakgambar": ("🧩 <b>Tebak Gambar Aktif!</b>\nGunakan perintah /tebakgambar untuk mulai bermain.", "tebakgambar"),
    }

    if data == "menu_main":
        try:
            chat_id = context.user_data.get("last_tebakgambar_chat_id")
            message_id = context.user_data.get("last_tebakgambar_message_id")
    
            if chat_id and message_id:
                await context.bot.delete_message(chat_id, message_id)
                context.user_data.pop("last_tebakgambar_chat_id", None)
                context.user_data.pop("last_tebakgambar_message_id", None)
                print("🧹 Tebak gambar dibersihkan.")
        except Exception as e:
            print(f"⚠️ Gagal hapus gambar: {e}")

        await query.message.reply_text(
            "🏠 <b>Kembali ke Menu Utama</b>",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )

        try:
            await query.message.delete()
        except Exception:
            pass
    
        return

    if data == "menu_info":
        try:
            await query.edit_message_text(
                "🤖 <b>Tentang UDBTech Bot</b>\n\n"
                "Bot multifungsi untuk produktivitas digital kamu.\n\n"
                "✨ <b>Fitur:</b>\n"
                "• Downloader — YouTube, TikTok, Instagram\n"
                "• Sticker Maker — buat stiker Telegram\n"
                "• AI Chat — Gemini AI\n"
                "• Converter — ubah PDF ↔ DOCX\n"
                "• Bot Tulis — ubah teks jadi tulisan tangan\n"
                "• Phone Lookup — cek identitas nomor HP\n"
                "• NIK Checker — validasi data penduduk\n"
                "• Akreditasi Kampus — cek BAN-PT\n"
                "• Tebak Gambar — game seru santai\n\n"
                "👨‍💻 <b>Developer Team:</b>\n"
                "• Angga ⚙️ — Struktur Bot & Coding Utama\n"
                "• Reza 🧠 — Integrasi Sistem & Logika AI\n"
                "• Irfan 🎨 — UI/UX & Visual\n"
                "• Adit 🔧 — Pengujian & Optimisasi\n\n"
                "🚀 <i>UDBTech — Smart Automation, Made Simple.</i>",
                parse_mode="HTML", reply_markup=back_button
            )
        except Exception:
            await query.edit_message_caption(
                caption="🤖 <b>Tentang UDBTech Bot</b>\n\n"
                "Bot multifungsi untuk produktivitas digital kamu.\n\n"
                "✨ <b>Fitur:</b>\n"
                "• Downloader — YouTube, TikTok, Instagram\n"
                "• Sticker Maker — buat stiker Telegram\n"
                "• AI Chat — Gemini AI\n"
                "• Converter — ubah PDF ↔ DOCX\n"
                "• Bot Tulis — ubah teks jadi tulisan tangan\n"
                "• Phone Lookup — cek identitas nomor HP\n"
                "• NIK Checker — validasi data penduduk\n"
                "• Akreditasi Kampus — cek BAN-PT\n"
                "• Tebak Gambar — game seru santai\n\n"
                "👨‍💻 <b>Developer Team:</b>\n"
                "• Angga ⚙️ — Struktur Bot & Coding Utama\n"
                "• Reza 🧠 — Integrasi Sistem & Logika AI\n"
                "• Irfan 🎨 — UI/UX & Visual\n"
                "• Adit 🔧 — Pengujian & Optimisasi\n\n"
                "🚀 <i>UDBTech — Smart Automation, Made Simple.</i>",
                parse_mode="HTML", reply_markup=back_button
            )
        return

    if data in menu_texts:
        msg, mode = menu_texts[data]
        context.user_data["mode"] = mode
        try:
            await query.edit_message_text(msg, parse_mode="HTML", reply_markup=back_button)
        except Exception:
            await query.edit_message_caption(caption=msg, parse_mode="HTML", reply_markup=back_button)
        return

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")

    async def loading(text="⏳ <i>Memproses...</i>"):
        msg = await update.message.reply_text(text, parse_mode="HTML")
        await asyncio.sleep(0.8)
        return msg

    if not mode:
        await update.message.reply_text("📋 Silakan pilih fitur dulu lewat menu utama.", reply_markup=get_main_menu())
        return

    msg_loading = None
    try:
        if mode == "downloader" and update.message.text:
            await downloader(update, context)

        elif mode == "sticker" and update.message.photo:
            msg_loading = await loading("🖼️ <i>Membuat stiker...</i>")
            await sticker_maker(update, context)

        elif mode == "ai_chatting" and update.message.text:
            msg_loading = await loading("🤖 <i>AI sedang berpikir...</i>")
            await ai_chat(update, context)
            return

        elif mode == "converter" and update.message.document:
            msg_loading = await loading("📄 <i>Mengonversi file...</i>")
            await convert_file(update, context)

        elif mode == "tulis":
            msg_loading = await loading("📝 <i>Menulis di kertas...</i>")
            await tulis_writer(update, context)

        elif mode == "lookup" and update.message.text:
            msg_loading = await loading("🔍 <i>Mencari data nomor...</i>")
            await phone_lookup(update, context)

        elif mode == "nik" and update.message.text:
            msg_loading = await loading("🔎 <i>Mencari data NIK...</i>")
            await nik_checker(update, context)

        elif mode == "akreditasi" and update.message.text:
            msg_loading = await loading("🎓 <i>Mengambil data akreditasi kampus...</i>")
            await cek_akreditasi(update, context)

        elif mode == "tebakgambar" and update.message.text:
            jawaban_benar = context.user_data.get("jawaban_tebakgambar", "").upper()
            jawaban_user = update.message.text.upper().strip()
            if not jawaban_benar:
                await update.message.reply_text("⚠️ Belum ada soal aktif. Ketik /tebakgambar dulu.")
            elif jawaban_user == jawaban_benar:
                await update.message.reply_text("🎉 Betul banget! Kamu jenius! 🧠🔥\nKetik /tebakgambar untuk main lagi.")
            else:
                await update.message.reply_text("❌ Salah! Coba lagi 😄")
            return

        else:
            await update.message.reply_text("⚠️ Format input tidak sesuai mode aktif.", reply_markup=get_main_menu())
            return

        if msg_loading:
            await msg_loading.delete()
        context.user_data["mode"] = None
        await update.message.reply_text("✅ Selesai! Kembali ke menu utama.", reply_markup=get_main_menu())

    except Exception as e:
        if msg_loading:
            try:
                await msg_loading.delete()
            except Exception:
                pass
        context.user_data["mode"] = None
        await update.message.reply_text(
            f"❌ Terjadi kesalahan:\n<code>{e}</code>",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("tebakgambar", tebak_gambar))
app.add_handler(CallbackQueryHandler(lihat_jawaban, pattern="^lihat_jawaban_tebak$"))
app.add_handler(CallbackQueryHandler(soal_baru, pattern="^soal_baru_tebak$"))

app.add_handler(CallbackQueryHandler(menu_callback, pattern="^menu_"))

app.add_handler(MessageHandler(filters.ALL, handle_message))

print("🤖 Bot Tele Running ...")
app.run_polling()
