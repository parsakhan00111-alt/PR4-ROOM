
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

NAME, UID, MODE, OPPONENT, MAP, POINTS = range(6)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["🎮 ثبت مسابقه"], ["❌ لغو"]]
    await update.message.reply_text(
        "👑 به PR4 ROOM خوش آمدید!\n\n"
        "برای ثبت مسابقه روی دکمه زیر بزنید.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard, resize_keyboard=True
        )
    )


async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("نام بازیکن را وارد کنید:")
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("آیدی فری فایر را وارد کنید:")
    return UID


async def get_uid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["uid"] = update.message.text
    keyboard = [["1v1", "2v2"], ["3v3", "4v4"]]
    await update.message.reply_text(
        "نوع مسابقه را انتخاب کنید:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return MODE


async def get_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = update.message.text
    if mode not in ["1v1", "2v2", "3v3", "4v4"]:
        await update.message.reply_text("یکی از گزینه‌های 1v1، 2v2 یا 4v4 را انتخاب کنید.")
        return MODE

    context.user_data["mode"] = mode
    await update.message.reply_text("نام حریف یا تیم مقابل را وارد کنید:")
    return OPPONENT


async def get_opponent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["opponent"] = update.message.text
    keyboard = [["Bermuda", "Kalahari", "Purgatory"]]
    await update.message.reply_text(
        "نقشه مسابقه را انتخاب کنید:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return MAP


async def get_map(update: Update, context: ContextTypes.DEFAULT_TYPE):
    game_map = update.message.text
    if game_map not in ["Bermuda", "Kalahari", "Purgatory"]:
        await update.message.reply_text("لطفاً یکی از نقشه‌ها را انتخاب کنید.")
        return MAP

    context.user_data["map"] = game_map
    await update.message.reply_text("مقدار امتیاز دلخواه را به عدد وارد کنید:")
    return POINTS


async def get_points(update: Update, context: ContextTypes.DEFAULT_TYPE):
    points = update.message.text.strip()

    if not points.isdigit() or int(points) <= 0:
        await update.message.reply_text("لطفاً یک عدد معتبر وارد کنید.")
        return POINTS

    data = context.user_data

    report = (
        "👑 درخواست جدید PR4 ROOM\n\n"
        f"👤 نام: {data['name']}\n"
        f"🆔 آیدی: {data['uid']}\n"
        f"⚔️ مود: {data['mode']}\n"
        f"🎮 حریف: {data['opponent']}\n"
        f"🗺 نقشه: {data['map']}\n"
        f"🏆 امتیاز توافقی: {points}\n"
    )

    if ADMIN_ID:
        await context.bot.send_message(
            chat_id=int(ADMIN_ID),
            text=report
        )

    await update.message.reply_text("✅ درخواست ثبت شد!\n\n" + report)
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ثبت مسابقه لغو شد.")
    return ConversationHandler.END


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است.")

    app = Application.builder().token(BOT_TOKEN).build()

    conversation = ConversationHandler(
        entry_points=[
            CommandHandler("register", register),
            MessageHandler(filters.Regex("^🎮 ثبت مسابقه$"), register),
        ],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            UID: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_uid)],
            MODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_mode)],
            OPPONENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_opponent)],
            MAP: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_map)],
            POINTS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_points)],
        },
        fallbacks=[CommandHandler("cancel", cancel),
                   MessageHandler(filters.Regex("^❌ لغو$"), cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conversation)

    print("PR4 ROOM Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
