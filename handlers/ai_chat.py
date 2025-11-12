import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from google import genai

def get_gemini_client(context):
    api_key = context.bot_data.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("API key Gemini belum diatur.")
    os.environ["GEMINI_API_KEY"] = api_key
    return genai.Client()

async def ai_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.strip()
    if not user_input:
        await update.message.reply_text("⚠️ Silakan ketik pesan untuk mulai ngobrol dengan AI.")
        return

    context.user_data["mode"] = "ai_chatting"
    back_button = InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Kembali ke Menu Utama", callback_data="menu_main")]]
    )

    if "chat_history" not in context.user_data:
        context.user_data["chat_history"] = []

    context.user_data["chat_history"].append({"role": "user", "text": user_input})

    identitas_keywords = [
        "kamu siapa", "model apa", "kamu model apa", "pakai model apa",
        "kamu buatan siapa", "siapa pembuatmu", "model ai apa"
    ]
    if any(k in user_input.lower() for k in identitas_keywords):
        reply = (
            "🤖 Aku adalah **AI UDBTech**, asisten pintar buatan tim UDBTech. "
            "Aku menggunakan sistem AI internal yang dikembangkan untuk membantu berbagai keperluan secara cepat dan akurat."
        )
        context.user_data["chat_history"].append({"role": "assistant", "text": reply})
        await update.message.reply_text(reply, parse_mode="Markdown", reply_markup=back_button)
        return

    try:
        client = get_gemini_client(context)
        conversation_text = "\n".join(
            [f"{h['role']}: {h['text']}" for h in context.user_data["chat_history"][-10:]]
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash" if len(user_input) < 300 else "gemini-2.5-pro",
            contents=conversation_text
        )

        reply = response.text.strip() if response.text else "⚠️ Tidak ada respon dari AI."
        context.user_data["chat_history"].append({"role": "assistant", "text": reply})

        await update.message.reply_text(reply, reply_markup=back_button)

    except Exception as e:
        await update.message.reply_text(f"❌ Gagal memproses: {e}", reply_markup=back_button)
