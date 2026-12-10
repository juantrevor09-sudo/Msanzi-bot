# bot.py - Mzansi Sure Prediction - @Msanzibot
# Admin: @Msanzi205 - ID: 8510949694

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

BOT_TOKEN = "9091016971:AAEfI-uAp5ooJEiOkKD4eZB8b1oIOVQPMq8"
ADMIN_ID = 8510949694
SITE_URL = "https://msanzi-prediction-site.vercel.app"

logging.basicConfig(level=logging.INFO)
users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users[user.id] = {"step": "waiting_voucher1", "name": user.first_name, "username": user.username}
    await update.message.reply_text(
        "🇿🇦 Welcome to Mzansi Sure Prediction!\n\n"
        f"Go to website first:\n{SITE_URL}\n\n"
        "Then send Voucher 1 here.\n\n"
        "STEP 1 - PACKAGE ONLY:\nSend Photo 1 + PIN 1 (OTT / 1Voucher ONLY)"
    )

async def receive_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id
    if uid not in users:
        users[uid] = {"step": "waiting_voucher1", "name": user.first_name, "username": user.username}
    photo_id = update.message.photo[-1].file_id
    state = users[uid]["step"]
    if state == "waiting_voucher1":
        users[uid]["photo1"] = photo_id
        users[uid]["step"] = "waiting_pin1"
        await update.message.reply_text("✅ Photo 1 received.\nNow send PIN 1 (8-16 numbers):")
    elif state == "waiting_voucher2":
        users[uid]["photo2"] = photo_id
        users[uid]["step"] = "waiting_pin2"
        await update.message.reply_text("✅ Photo 2 received.\nNow send PIN 2 (8-16 numbers, NOT same as PIN 1):")
    else:
        await update.message.reply_text("⏳ Please wait for admin approval. Do NOT send another voucher yet.")

async def receive_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id
    text = update.message.text.strip()
    if uid not in users:
        users[uid] = {"step": "waiting_voucher1", "name": user.first_name, "username": user.username}
    state = users[uid]["step"]

    if state == "waiting_pin1":
        if not text.isdigit() or not (8 <= len(text) <= 16):
            await update.message.reply_text("❌ Invalid PIN 1 - Must be 8-16 numbers only. Send again:")
            return
        users[uid]["pin1"] = text
        users[uid]["step"] = "pause1_waiting_admin"
        await update.message.reply_text("⏳ Voucher 1 Valid. Sent to Admin.\nLoading... Please Wait.\nDo NOT buy delivery yet.")
        caption = f"🔔 STEP 1 - PACKAGE\nName: {users[uid]['name']}\nUsername: @{users[uid]['username']}\nUser ID: {uid}\nPIN 1: {text}\n\nApprove access?"
        keyboard = [[InlineKeyboardButton("✅ Allow Proceed", callback_data=f"allow1_{uid}"), InlineKeyboardButton("❌ Decline", callback_data=f"decline1_{uid}")]]
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=users[uid]["photo1"], caption=caption, reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if state == "waiting_pin2":
        if not text.isdigit() or not (8 <= len(text) <= 16):
            await update.message.reply_text("❌ Invalid PIN 2 - Must be 8-16 numbers only. Send again:")
            return
        if text == users[uid].get("pin1"):
            await update.message.reply_text("❌ PIN 2 cannot be same as PIN 1. Buy a NEW voucher. Send new PIN 2:")
            return
        users[uid]["pin2"] = text
        users[uid]["step"] = "pause2_waiting_admin"
        await update.message.reply_text("⏳ Voucher 2 Valid. Sent to Admin.\nLoading... Please Wait.\nDo NOT expect code yet.")
        caption2 = f"🔔 STEP 2 - DELIVERY\nName: {users[uid]['name']}\nUsername: @{users[uid]['username']}\nUser ID: {uid}\nDelivery: {users[uid].get('delivery_method','Telegram')} - R{users[uid].get('delivery_price','80')}\nPIN 1: {users[uid].get('pin1')}\nPIN 2: {text}\n\nApprove access?"
        keyboard2 = [[InlineKeyboardButton("✅ Allow Proceed", callback_data=f"allow2_{uid}"), InlineKeyboardButton("❌ Decline", callback_data=f"decline2_{uid}")]]
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=users[uid]["photo2"], caption=caption2, reply_markup=InlineKeyboardMarkup(keyboard2))
        return

    if state == "pause1_approved":
        prices = {"telegram": "80", "email": "100", "facebook": "100", "gmail": "100"}
        choice = text.lower()
        if choice in prices:
            users[uid]["delivery_method"] = text.capitalize()
            users[uid]["delivery_price"] = prices[choice]
            users[uid]["step"] = "waiting_voucher2"
            await update.message.reply_text(f"✅ Delivery: {text.capitalize()} - R{prices[choice]}\n\nNow send Voucher 2 - Delivery ONLY:\nBuy OTT / 1Voucher R{prices[choice]}\nSend Photo 2 + PIN 2 here.")
        else:
            await update.message.reply_text("Choose delivery: Type Telegram / Email / Facebook / Gmail")
        return

    await update.message.reply_text("Send Photo 1 + PIN 1 first. Type /start to restart.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action, uid_str = query.data.split("_")
    uid = int(uid_str)
    if uid not in users:
        await query.edit_message_caption("User not found / restarted.")
        return
    if action == "allow1":
        users[uid]["step"] = "pause1_approved"
        await query.edit_message_caption(f"✅ APPROVED - STEP 1 PACKAGE\nUser: @{users[uid]['username']} - ID: {uid}\nPIN 1: {users[uid].get('pin1')}")
        await context.bot.send_message(chat_id=uid, text=f"✅ STEP 1 APPROVED!\n\nYour code buying fee is approved.\nNow choose delivery method:\n\nTap to continue automatically:\n{SITE_URL}/?step=5\n\nOr type here: Telegram / Email / Facebook / Gmail")
    elif action == "decline1":
        users[uid]["step"] = "waiting_voucher1"
        await query.edit_message_caption(f"❌ DECLINED - STEP 1\nUser: @{users[uid]['username']}")
        await context.bot.send_message(chat_id=uid, text="❌ Voucher 1 Declined by Admin. Please send a valid voucher. Type /start to try again.")
    elif action == "allow2":
        users[uid]["step"] = "completed"
        await query.edit_message_caption(f"✅ APPROVED - STEP 2 DELIVERY\nUser: @{users[uid]['username']} - ID: {uid}\nPIN 2: {users[uid].get('pin2')}\nNow send code to client via {users[uid].get('delivery_method')}")
        await context.bot.send_message(chat_id=uid, text=f"✅ STEP 2 APPROVED!\n\n🎉 CONGRATULATIONS!\nYour Code Is In Progress...\n\nTap to see status:\n{SITE_URL}/?step=7\n\nYou will receive your code in 5-15 mins via your chosen delivery method.")
    elif action == "decline2":
        users[uid]["step"] = "waiting_voucher2"
        await query.edit_message_caption(f"❌ DECLINED - STEP 2\nUser: @{users[uid]['username']}")
        await context.bot.send_message(chat_id=uid, text="❌ Voucher 2 Declined. Please send a valid delivery voucher.")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, receive_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot running - @Msanzibot")
    app.run_polling()
