
import os
import logging

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

NAME, MODE, OPPONENT, OPPONENT_USERNAME, MAP, PRICE, CUSTOM_RULES = range(7)

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [["🎮 ثبت مسابقه"]],
    resize_keyboard=True
)


def make_keyboard(options=None):
    rows = list(options or [])
    rows.append(["❌ لغو"])
    return ReplyKeyboardMarkup(
        rows,
        resize_keyboard=True
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    await update.message.reply_text(
        "👑 به PR4 ROOM خوش آمدید!\n\n"
        "برای ثبت مسابقه روی دکمه زیر بزنید.",
        reply_markup=MAIN_KEYBOARD
    )

    return ConversationHandler.END


async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    user = update.effective_user

    context.user_data["telegram_id"] = user.id
    context.user_data["username"] = (
        f"@{user.username}" if user.username else "ندارد"
    )

    await update.message.reply_text(
        "👤 نام بازیکن را وارد کنید:",
        reply_markup=make_keyboard()
    )

    return NAME


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    await update.message.reply_text(
        "❌ ثبت مسابقه لغو شد.\n\n"
        "👑 به منوی اصلی PR4 ROOM برگشتید.",
        reply_markup=MAIN_KEYBOARD
    )

    return ConversationHandler.END


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.strip()

    if not name:
        await update.message.reply_text("نام معتبر وارد کنید.")
        return NAME

    context.user_data["name"] = name

    await update.message.reply_text(
        "⚔️ نوع مسابقه را انتخاب کنید:",
        reply_markup=make_keyboard([
            ["1v1", "2v2"],
            ["3v3", "4v4"]
        ])
    )

    return MODE


async def get_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = update.message.text.strip()

    if mode not in ["1v1", "2v2", "3v3", "4v4"]:
        await update.message.reply_text(
            "لطفاً یکی از مودهای موجود را انتخاب کنید.",
            reply_markup=make_keyboard([
                ["1v1", "2v2"],
                ["3v3", "4v4"]
            ])
        )
        return MODE

    context.user_data["mode"] = mode

    await update.message.reply_text(
        "🎮 نام حریف یا تیم مقابل را وارد کنید:",
        reply_markup=make_keyboard()
    )

    return OPPONENT


async def get_opponent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    opponent = update.message.text.strip()

    if not opponent:
        await update.message.reply_text("نام حریف را وارد کنید.")
        return OPPONENT

    context.user_data["opponent"] = opponent

    await update.message.reply_text(
        "🆔 یوزرنیم تلگرام طرف مقابل را وارد کنید:\n\n"
        "مثال: @username",
        reply_markup=make_keyboard()
    )

    return OPPONENT_USERNAME


async def get_opponent_username(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    username = update.message.text.strip()

    if not username.startswith("@") or len(username) < 2:
        await update.message.reply_text(
            "⚠️ یوزرنیم معتبر وارد کنید.\n"
            "مثال: @username",
            reply_markup=make_keyboard()
        )
        return OPPONENT_USERNAME

    context.user_data["opponent_username"] = username

    await update.message.reply_text(
        "🗺 نقشه مسابقه را انتخاب کنید:",
        reply_markup=make_keyboard([
            ["Bermuda", "Kalahari", "Purgatory"]
        ])
    )

    return MAP


async def get_map(update: Update, context: ContextTypes.DEFAULT_TYPE):
    game_map = update.message.text.strip()

    if game_map not in ["Bermuda", "Kalahari", "Purgatory"]:
        await update.message.reply_text(
            "لطفاً یکی از نقشه‌های موجود را انتخاب کنید.",
            reply_markup=make_keyboard([
                ["Bermuda", "Kalahari", "Purgatory"]
            ])
        )
        return MAP

    context.user_data["map"] = game_map

    await update.message.reply_text(
        "💰 قیمت توافقی را وارد کنید:",
        reply_markup=make_keyboard()
    )

    return PRICE


async def get_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    price = update.message.text.strip()

    if not price.isdigit() or int(price) <= 0:
        await update.message.reply_text(
            "⚠️ لطفاً یک قیمت معتبر و بزرگ‌تر از صفر وارد کنید.",
            reply_markup=make_keyboard()
        )
        return PRICE

    context.user_data["price"] = price

    await update.message.reply_text(
        "📜 قوانین کاستوم مسابقه را وارد کنید:\n\n"
        "تمام قوانین موردنظر خود را بنویسید.\n"
        "اگر مسابقه قانون خاصی ندارد، عبارت «ندارد» را ارسال کنید.",
        reply_markup=make_keyboard()
    )

    return CUSTOM_RULES


async def get_custom_rules(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    custom_rules = update.message.text.strip()

    if not custom_rules:
        await update.message.reply_text(
            "⚠️ لطفاً قوانین کاستوم را وارد کنید "
            "یا بنویسید «ندارد».",
            reply_markup=make_keyboard()
        )
        return CUSTOM_RULES

    context.user_data["custom_rules"] = custom_rules

    data = context.user_data.copy()

    report = (
        "👑 درخواست جدید PR4 ROOM\n"
        "━━━━━━━━━━━━━━\n\n"
        f"👤 نام بازیکن: {data['name']}\n"
        f"🆔 یوزرنیم تلگرام ثبت‌کننده: {data['username']}\n"
        f"🔢 آیدی عددی ثبت‌کننده: {data['telegram_id']}\n"
        f"⚔️ مود مسابقه: {data['mode']}\n"
        f"🎮 نام حریف: {data['opponent']}\n"
        f"🆔 یوزرنیم تلگرام حریف: {data['opponent_username']}\n"
        f"🗺 نقشه: {data['map']}\n"
        f"💰 قیمت توافقی: {data['price']}\n"
        f"📜 قوانین کاستوم:\n{data['custom_rules']}\n"
        "\n━━━━━━━━━━━━━━"
    )

    try:
        await context.bot.send_message(
            chat_id=int(ADMIN_ID),
            text=report
        )

    except Exception:
        logging.exception("Could not send report to admin")

        await update.message.reply_text(
            "❌ ارسال گزارش ناموفق بود. لطفاً دوباره تلاش کنید.",
            reply_markup=MAIN_KEYBOARD
        )

        context.user_data.clear()
        return ConversationHandler.END

    await update.message.reply_text(
        "✅ درخواست مسابقه با موفقیت ثبت شد!\n\n"
        + report,
        reply_markup=MAIN_KEYBOARD
    )

    context.user_data.clear()

    return ConversationHandler.END


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "برای شروع ثبت مسابقه از دکمه زیر استفاده کنید.",
        reply_markup=MAIN_KEYBOARD
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است.")

    if not ADMIN_ID or not ADMIN_ID.isdigit():
        raise RuntimeError("ADMIN_ID باید آیدی عددی ادمین باشد.")

    app = Application.builder().token(BOT_TOKEN).build()

    conversation = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CommandHandler("register", register),
            MessageHandler(
                filters.Regex(r"^🎮 ثبت مسابقه$"),
                register
            ),
        ],

        states={
            NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_name
                )
            ],

            MODE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_mode
                )
            ],

            OPPONENT: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_opponent
                )
            ],

            OPPONENT_USERNAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_opponent_username
                )
            ],

            MAP: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_map
                )
            ],

            PRICE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_price
                )
            ],

            CUSTOM_RULES: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_custom_rules
                )
            ],
        },

        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(
                filters.Regex(r"^❌ لغو$"),
                cancel
            ),
        ],

        allow_reentry=True,
    )

    app.add_handler(conversation)

    app.add_handler(
        MessageHandler(
            filters.Regex(r"^❌ لغو$"),
            cancel
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            unknown
        )
    )

    print("PR4 ROOM Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
