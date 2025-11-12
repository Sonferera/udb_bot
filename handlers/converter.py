import os
import tempfile
import requests
from telegram import Update
from telegram.ext import ContextTypes

GOTENBERG_URL = "http://localhost:5657/forms/libreoffice/convert"
API_KEY = None 

async def convert_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    file_name = document.file_name.lower()

    tmp_input = os.path.join(tempfile.gettempdir(), file_name)
    new_file = await document.get_file()
    await new_file.download_to_drive(tmp_input)

    tmp_output_pdf = tmp_input.replace(".docx", ".pdf")
    tmp_output_docx = tmp_input.replace(".pdf", ".docx")

    try:
        if file_name.endswith(".pdf"):
            await update.message.reply_text("⏳ Mengonversi PDF → DOCX ...")

            with open(tmp_input, "rb") as f:
                files = {"files": (file_name, f)}
                data = {"convertTo": "docx"}
                headers = {"X-Api-Key": API_KEY} if API_KEY else {}
                r = requests.post(GOTENBERG_URL, files=files, data=data, headers=headers)

            if r.status_code == 200:
                with open(tmp_output_docx, "wb") as out:
                    out.write(r.content)
                await update.message.reply_document(
                    document=open(tmp_output_docx, "rb"),
                    filename=os.path.basename(tmp_output_docx),
                    caption="✅ Konversi selesai (PDF → DOCX)"
                )
            else:
                await update.message.reply_text(f"❌ Gagal konversi PDF → DOCX.\nRespon: {r.status_code} {r.text}")

        elif file_name.endswith(".docx"):
            await update.message.reply_text("⏳ Mengonversi DOCX → PDF ...")

            with open(tmp_input, "rb") as f:
                files = {"files": (file_name, f)}
                data = {"convertTo": "pdf"}
                headers = {"X-Api-Key": API_KEY} if API_KEY else {}
                r = requests.post(GOTENBERG_URL, files=files, data=data, headers=headers)

            if r.status_code == 200:
                with open(tmp_output_pdf, "wb") as out:
                    out.write(r.content)
                await update.message.reply_document(
                    document=open(tmp_output_pdf, "rb"),
                    filename=os.path.basename(tmp_output_pdf),
                    caption="✅ Konversi selesai (DOCX → PDF)"
                )
            else:
                await update.message.reply_text(f"❌ Gagal konversi DOCX → PDF.\nRespon: {r.status_code} {r.text}")

        else:
            await update.message.reply_text("⚠️ Format tidak didukung. Kirim *.pdf* atau *.docx* saja.")

    except Exception as e:
        await update.message.reply_text(f"❌ Terjadi kesalahan: {e}")

    finally:
        for f in [tmp_input, tmp_output_pdf, tmp_output_docx]:
            try:
                if os.path.exists(f):
                    os.remove(f)
            except:
                pass

