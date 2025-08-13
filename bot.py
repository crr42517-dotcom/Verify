import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# STATES
NUMBER, OTP, OFFER = range(3)

# -------- CONFIG --------
BOT_TOKEN = "8439593248:AAEjn70GTURunmvMo26Vma6ajTywo4N9FZI"  # <-- Apna token yahan daalo
OTP_URL = "https://oopk.online/alijan007/otp.php"

SUPPORT_GROUP_LINK = "https://t.me/Discuss_group33"  # <-- Apna group link yahan daalo

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 11; Mobile) AppleWebKit/537.36 Chrome/138.0.0 Mobile Safari/537.36",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://oopk.online",
    "Referer": "https://oopk.online/alijan007/otp.php",
}
# ------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# START command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    promo_msg = (
        "🎵 Jazz Free Internet & SMS Offers! 🎁\n\n"
        "🚀 Powered by Musa Rajput🌟\n\n"
        "📦 Available Jazz Offers:\n"
        "• 📊 30 DAY 100GB — High-speed data package\n"
        "• 💬 100 DAY 100GB\n\n"
        "⚡ How it works:\n"
        "1️⃣ Enter your Jazz number\n"
        "2️⃣ Verify with OTP\n"
        "3️⃣ Choose your offer\n"
        "4️⃣ Enjoy your free package!\n\n"
        "⚠️ Note: OTP verification is required for activation. Make sure your Jazz number is active.\n\n"
        "💬 Need help or have questions? Join our support channels below!"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Verify OTP 📱", callback_data="verify")],
        [InlineKeyboardButton("Support Group 💬", url=SUPPORT_GROUP_LINK)]
    ])

    await update.message.reply_text(promo_msg, reply_markup=keyboard)

# Verify button clicked (updated so promo msg stays)
async def verify_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Purana promo message delete nahi hoga
    await context.bot.send_message(
        chat_id=query.message.chat_id,
        text="Please enter your Jazz number (e.g. 923001234567):"
    )

    return NUMBER

# Create session for cookies
def create_session():
    s = requests.Session()
    s.headers.update(DEFAULT_HEADERS)
    return s

# Number received
async def number_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    number = update.message.text.strip()
    if not number.isdigit():
        await update.message.reply_text("❌ Invalid number! Send digits only.")
        return NUMBER

    context.user_data["msisdn"] = number
    session = create_session()
    context.user_data["session"] = session

    try:
        resp = session.post(OTP_URL, data={"msisdn": number}, timeout=15)
    except Exception as e:
        await update.message.reply_text("Error sending OTP. Try again later.")
        return ConversationHandler.END

    if "otp" in resp.text.lower() or "success" in resp.text.lower():
        await update.message.reply_text("📩 OTP sent! Please enter the OTP you received:")
        return OTP
    else:
        await update.message.reply_text(f"❌ Failed to send OTP:\n{resp.text}")
        return ConversationHandler.END

# OTP received
async def otp_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    otp = update.message.text.strip()
    if not otp.isdigit():
        await update.message.reply_text("❌ OTP should be digits only.")
        return OTP

    msisdn = context.user_data.get("msisdn")
    session = context.user_data.get("session")

    try:
        resp = session.post(OTP_URL, data={"msisdn": msisdn, "otp": otp}, timeout=15)
    except Exception:
        await update.message.reply_text("Error verifying OTP. Try later.")
        return ConversationHandler.END

    if "success" in resp.text.lower() or "verified" in resp.text.lower():
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📊 30 DAY 100GB", callback_data="offer1")],
            [InlineKeyboardButton("💬 100 DAY 100GB", callback_data="offer2")]
        ])
        await update.message.reply_text("✅ Verification successful!\nSelect your offer:", reply_markup=keyboard)
        return OFFER
    else:
        await update.message.reply_text(f"❌ OTP verification failed:\n{resp.text}")
        return ConversationHandler.END

# Offer selected
async def offer_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    offer_map = {
        "offer1": "📊 30 DAY 100GB",
        "offer2": "💬 100 DAY 100GB"
    }
    offer_name = offer_map.get(query.data, "Unknown Offer")
    await query.edit_message_text(f"🎉 {offer_name} activated successfully! Enjoy your package.")
    return ConversationHandler.END

# Cancel
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Verification canceled.")
    return ConversationHandler.END

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(verify_button, pattern="^verify$")],
        states={
            NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, number_received)],
            OTP: [MessageHandler(filters.TEXT & ~filters.COMMAND, otp_received)],
            OFFER: [CallbackQueryHandler(offer_selected, pattern="^offer")]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.run_polling()

if __name__ == "__main__":
    main()
