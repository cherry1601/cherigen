"""Step 1: Telegram bot with profiles and resume upload."""
import io
import logging
import os
import sqlite3

import pdfplumber
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)  # keeps the token out of logs

db = sqlite3.connect("jobbot.db")
db.executescript("""
CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    resume_text TEXT,
    UNIQUE (user_id, name)
);
CREATE TABLE IF NOT EXISTS active (
    user_id INTEGER PRIMARY KEY,
    profile_id INTEGER NOT NULL
);
""")


def active_profile(user_id):
    """Return (id, name, resume_text) of the selected profile, or None."""
    return db.execute(
        "SELECT p.id, p.name, p.resume_text FROM active a "
        "JOIN profiles p ON p.id = a.profile_id WHERE a.user_id = ?",
        (user_id,),
    ).fetchone()


def set_active(user_id, profile_id):
    with db:
        db.execute("INSERT OR REPLACE INTO active VALUES (?, ?)", (user_id, profile_id))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name
    await update.message.reply_text(
        f"🚀 Hey {name}, I'm Cherigen!\n"
        "Your personal job-hunting sidekick. Let's land that role! 💼✨\n\n"
        "🎯 Get started:\n"
        "👤 /addprofile <name> - create a profile\n"
        "🔄 /switch <name> - change profile\n"
        "📋 /profiles - see all profiles\n"
        "📄 /myresume - view your saved resume\n\n"
        "📎 Then drop your resume PDF right here.\n\n"
        "🔮 Coming soon: job matching, tailored resumes and interview prep.\n"
        "💪 Every application is one step closer!"
    )


async def add_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = " ".join(context.args).strip().title()
    if not name:
        await update.message.reply_text("Usage: /addprofile Ravi")
        return
    user_id = update.effective_user.id
    try:
        with db:
            cur = db.execute("INSERT INTO profiles (user_id, name) VALUES (?, ?)", (user_id, name))
    except sqlite3.IntegrityError:
        await update.message.reply_text(f"{name} already exists. Use /switch {name}")
        return
    set_active(user_id, cur.lastrowid)
    await update.message.reply_text(f"👤 {name} created and selected. Now send the resume PDF.")


async def switch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = " ".join(context.args).strip().title()
    user_id = update.effective_user.id
    row = db.execute("SELECT id FROM profiles WHERE user_id = ? AND name = ?", (user_id, name)).fetchone()
    if not row:
        await update.message.reply_text("Profile not found. Check /profiles")
        return
    set_active(user_id, row[0])
    await update.message.reply_text(f"👤 Now working on {name}'s profile.")


async def list_profiles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    rows = db.execute("SELECT name FROM profiles WHERE user_id = ?", (user_id,)).fetchall()
    current = active_profile(user_id)
    lines = [f"{'✅' if current and current[1] == n else '•'} {n}" for (n,) in rows]
    await update.message.reply_text("\n".join(lines) or "No profiles yet. Use /addprofile <name>")


async def upload_resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    profile = active_profile(update.effective_user.id)
    if not profile:
        await update.message.reply_text("First create a profile: /addprofile <name>")
        return
    try:
        file = await update.message.document.get_file()
        data = await file.download_as_bytearray()
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
    except Exception:
        logging.exception("Could not read resume")
        await update.message.reply_text("I couldn't read that PDF. Please try another file.")
        return
    if not text:
        await update.message.reply_text("No text found. This looks like a scanned PDF.")
        return
    with db:
        db.execute("UPDATE profiles SET resume_text = ? WHERE id = ?", (text, profile[0]))
    await update.message.reply_text(f"✅ Saved resume for {profile[1]} ({len(text.split())} words).")


async def my_resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    profile = active_profile(update.effective_user.id)
    if not profile or not profile[2]:
        await update.message.reply_text("No resume saved for the current profile.")
        return
    await update.message.reply_text(f"👤 {profile[1]}\n\n{profile[2][:4000]}")


def main():
    app = Application.builder().token(os.environ["TELEGRAM_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addprofile", add_profile))
    app.add_handler(CommandHandler("switch", switch))
    app.add_handler(CommandHandler("profiles", list_profiles))
    app.add_handler(CommandHandler("myresume", my_resume))
    app.add_handler(MessageHandler(filters.Document.PDF, upload_resume))
    app.run_polling()


if __name__ == "__main__":
    main()
