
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
CHANNEL_URL = "https://t.me/tezkoboyt_news"

WEB_APP_URL = "https://zynex770-dot.github.io/tezkoboyt-v3/?v=2"

logging.basicConfig(level=logging.INFO)


def subscription_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "📢 Подписаться на канал",
                url=CHANNEL_URL
            )
        ],
        [
            InlineKeyboardButton(
                "✅ Проверить подписку",
                callback_data="check_subscription"
            )
        ]
    ])


def app_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🚀 Открыть TEZKOBOYT",
                web_app=WebAppInfo(url=WEB_APP_URL)
            )
        ]
    ])


async def is_subscribed(bot, user_id):
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL,
            user_id=user_id
        )

        return (
            member.status in ("member", "administrator", "creator")
            or (
                member.status == "restricted"
                and getattr(member, "is_member", False)
            )
        )

    except Exception:
        logging.exception("Subscription check failed")
        return False


async def delete_old_message(context, chat_id):
    old_message_id = context.user_data.get("last_bot_message_id")

    if old_message_id:
        try:
            await context.bot.delete_message(
                chat_id=chat_id,
                message_id=old_message_id
            )
        except Exception:
            logging.info("Old message could not be deleted")

    context.user_data.pop("last_bot_message_id", None)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    await delete_old_message(context, chat_id)

    if await is_subscribed(context.bot, user_id):

        message = await update.message.reply_text(
            "🎉 Добро пожаловать в TEZKOBOYT!\n\n"
            "Ваша подписка подтверждена.\n"
            "Откройте приложение:",
            reply_markup=app_keyboard()
        )

    else:

        message = await update.message.reply_text(
            "👋 Добро пожаловать в TEZKOBOYT!\n\n"
            "Чтобы продолжить, подпишитесь на наш Telegram-канал:",
            reply_markup=subscription_keyboard()
        )

    context.user_data["last_bot_message_id"] = message.message_id


async def check_subscription(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if await is_subscribed(context.bot, user_id):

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


def main():

    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не установлен")

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CallbackQueryHandler(
            check_subscription,
            pattern="^check_subscription$"
        )
    )

    application.run_polling()


if __name__ == "__main__":
    main()
