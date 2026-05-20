import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from tinydb import TinyDB, Query
from datetime import datetime, timedelta

# Bot token from Railway environment variable
TOKEN = os.getenv("BOT_TOKEN")

# TinyDB database
db = TinyDB("db.json")
users = db.table("users")

# ---------------- USER FUNCTIONS ----------------
def get_user(user_id):
    User = Query()
    return users.get(User.id == user_id)

def add_user(user_id):
    users.insert({
        "id": user_id,
        "tries": 0,
        "premium_until": None,
        "referrals": 0
    })

def add_premium(user_id, hours=8):
    User = Query()
    expiry = datetime.utcnow() + timedelta(hours=hours)
    users.update({"premium_until": expiry.isoformat()}, User.id == user_id)

def increment_tries(user_id):
    User = Query()
    user = get_user(user_id)
    users.update({"tries": user["tries"] + 1}, User.id == user_id)

# ---------------- START COMMAND ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not get_user(user.id):
        add_user(user.id)
    await update.message.reply_text(
        "👋 Welcome To Video Extract Bot\n\n"
        "📥 Send Terabox / TeraLinkShare Link\n"
        "🎁 3 Free Extracts Daily"
    )

# ---------------- LINK HANDLER ----------------
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = get_user(user_id)
    now = datetime.utcnow()

    premium = None
    if user.get("premium_until"):
        premium = datetime.fromisoformat(user["premium_until"])

    # PREMIUM USER
    if premium and premium > now:
        await update.message.reply_text("✅ Premium Active\n\n🎬 Extracting Video...")
        await update.message.reply_video(
            video="https://samplelib.com/lib/preview/mp4/sample-5s.mp4",
            supports_streaming=True,
            caption="✅ Video Extracted"
        )
        return

    # FREE TRIES
    if user["tries"] < 3:
        increment_tries(user_id)
        left = 3 - (user["tries"] + 1)
        await update.message.reply_text(f"🎬 Extracting Video...\n\n🎁 Free Left: {left}")
        await update.message.reply_video(
            video="https://samplelib.com/lib/preview/mp4/sample-5s.mp4",
            supports_streaming=True,
            caption="✅ Video Extracted"
        )
    else:
        keyboard = [
            [InlineKeyboardButton("🎥 Watch Ad (8h)", url="https://shrinkme.io/example")],
            [InlineKeyboardButton("👥 Refer Friend (8h)", url=f"https://t.me/Terabox_link_convert_to_videobot?start={user_id}")],
            [InlineKeyboardButton("📺 Watch Tutorial", url="https://youtube.com/example")]
        ]
        await update.message.reply_text(
            "❌ Daily Limit Reached\n\nChoose Option:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# ---------------- RUN BOT ----------------
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT, handle_link))
print("Bot Running...")
app.run_polling()