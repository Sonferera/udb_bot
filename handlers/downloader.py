import os
import tempfile
import yt_dlp
import requests
from telegram import Update
from telegram.ext import ContextTypes

MAX_FILE_SIZE_MB = 45

def _too_big(path: str) -> bool:
    return os.path.getsize(path) > MAX_FILE_SIZE_MB * 1024 * 1024

YDL_OPTS_BASE = {
    "quiet": True,
    "noprogress": True,
    "geo_bypass": True,
    "retries": 999,
    "fragment_retries": 999,
    "skip_unavailable_fragments": True,
    "http_chunk_size": 1048576,
    "nocheckcertificate": True,
}


async def downloader(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Return True jika sukses kirim video ke Telegram, False kalau gagal."""
    url = (update.message.text or "").strip()
    await update.message.reply_text("⏳ Sedang menyiapkan unduhan...")

    try:
        if "youtube.com" in url or "youtu.be" in url:
            return await download_youtube(update, url)
        elif "tiktok.com" in url:
            return await download_tiktok(update, url)
        elif "instagram.com" in url:
            return await download_instagram(update, url)
        else:
            await update.message.reply_text("❌ URL tidak dikenali. Kirim link YouTube, TikTok, atau Instagram.")
            return False
    except Exception:
        # diam saja kalau gagal total
        return False


# ========== YOUTUBE ==========
async def download_youtube(update: Update, url: str) -> bool:
    ydl_opts = {
        **YDL_OPTS_BASE,
        "outtmpl": "%(title)s.%(ext)s",
        "paths": {"home": tempfile.gettempdir()},
        "format": "bv*[height<=720]+ba/b",
        "extractor_args": {"youtube": {"player_client": ["android"]}},
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        if _too_big(file_path):
            os.remove(file_path)
            return False

        with open(file_path, "rb") as f:
            await update.message.reply_video(f, caption=f"✅ {info.get('title', 'Video YouTube')}")
        os.remove(file_path)
        return True
    except Exception:
        return False


# ========== TIKTOK ==========
async def download_tiktok(update: Update, url: str) -> bool:
    try:
        await update.message.reply_text("🎵 Mengambil video TikTok tanpa watermark...")
        api = f"https://www.tikwm.com/api/?url={url}"
        r = requests.get(api)
        data = r.json().get("data", {})
        video_url = data.get("play")
        caption = data.get("title", "Video TikTok")

        if not video_url:
            return False

        rv = requests.get(video_url)
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            tmp.write(rv.content)
            tmp.flush()
            tmp_path = tmp.name

        if _too_big(tmp_path):
            os.remove(tmp_path)
            return False

        with open(tmp_path, "rb") as f:
            await update.message.reply_video(f, caption=f"✅ {caption}")

        os.remove(tmp_path)
        return True
    except Exception:
        return False


# ========== INSTAGRAM ==========
async def download_instagram(update: Update, url: str) -> bool:
    try:
        await update.message.reply_text("📸 Mengunduh konten Instagram...")

        ydl_opts = {
            **YDL_OPTS_BASE,
            "outtmpl": "%(title)s.%(ext)s",
            "paths": {"home": tempfile.gettempdir()},
            "format": "mp4",
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        if _too_big(file_path):
            os.remove(file_path)
            return False

        with open(file_path, "rb") as f:
            await update.message.reply_video(f, caption=f"✅ {info.get('title', 'Video Instagram')}")

        os.remove(file_path)
        return True
    except Exception:
        return False
