
import os
from fastapi import FastAPI, HTTPException
from telegram import Bot

app = FastAPI(title="TEZKOBOYT API")

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@tezkoboyt_news"

@app.get("/")
async def home():
    return {"status": "TEZKOBOYT API is running"}

@app.get("/check-subscription/{user_id}")
async def check_subscription(user_id: int):
    if not BOT_TOKEN:
        raise HTTPException(status_code=500, detail="Bot token is not configured")

    try:
        async with Bot(token=BOT_TOKEN) as bot:
            member = await bot.get_chat_member(
                chat_id=CHANNEL,
                user_id=user_id
            )

        is_subscribed = member.status in ("member", "administrator", "creator")

        return {
            "subscribed": is_subscribed,
            "channel": CHANNEL
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not verify subscription"
        )
