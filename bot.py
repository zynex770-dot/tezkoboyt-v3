
import os
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@tezkoboyt_news"
WEB_APP_URL = "https://zynex770-dot.github.io/tezkoboyt-v3/"

logging.basicConfig(level=logging.INFO)


def subscription_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "📢 Подписаться на канал",
            url="https://t.me/tezkoboyt_news"
        )],
        [InlineKeyboardButton(
            "✅ Проверить подписку",
            callback_data="check_subscription"
        )]
    ])


def app_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🚀 Открыть TEZKOBOYT",
            web_app=WebAppInfo(url=WEB_APP_URL)
        )]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Добро пожаловать в TEZKOBOYT!\n\n"
        "Чтобы продолжить, подпишитесь на наш Telegram-канал:",
        reply_markup=subscription_keyboard()
    )


async def check_subscription(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    try:
        member = await context.bot.get_chat_member(
            chat_id=CHANNEL,
            user_id=user_id
        )

        subscribed = (
            member.status in ("member", "administrator", "creator")
            or (
                member.status == "restricted"
                and getattr(member, "is_member", False)
            )
        )

        if subscribed:
            await query.edit_message_text(
                "🎉 Отлично! Подписка подтверждена.\n\n"
                "Теперь вы можете открыть TEZKOBOYT:",
                reply_markup=app_keyboard()
            )
        else:
            await query.answer(
                "Сначала подпишитесь на канал!",
                show_alert=True
            )

    except Exception:
        await query.answer(
            "Не удалось проверить подписку. Попробуйте позже.",
            show_alert=True
        )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не установлен")

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        CallbackQueryHandler(
            check_subscription,
            pattern="^check_subscription$"
        )
    )

    application.run_polling()


if __name__ == "__main__":
    main()
