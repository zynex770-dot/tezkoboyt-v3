
import os
import json
import time
import hmac
import hashlib
from urllib.parse import parse_qsl

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from telegram import Bot

app = FastAPI(title="TEZKOBOYT API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://zynex770-dot.github.io"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@tezkoboyt_news"


class SubscriptionRequest(BaseModel):
    init_data: str = Field(min_length=1, max_length=10000)


def verify_telegram_init_data(init_data: str):
    if not BOT_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="Bot token is not configured"
        )

    try:
        parsed = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = parsed.pop("hash", None)

        if not received_hash:
            raise ValueError("Missing hash")

        data_check_string = "\n".join(
            f"{key}={value}"
            for key, value in sorted(parsed.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            raise ValueError("Invalid signature")

        auth_date = int(parsed.get("auth_date", "0"))
        now = int(time.time())

        if auth_date > now + 60 or now - auth_date > 86400:
            raise ValueError("Expired authentication")

        user = json.loads(parsed["user"])
        return int(user["id"])

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired Telegram data"
        )


@app.get("/")
async def home():
    return {"status": "TEZKOBOYT API is running"}


@app.post("/check-subscription")
async def check_subscription(data: SubscriptionRequest):
    user_id = verify_telegram_init_data(data.init_data)

    try:
        async with Bot(token=BOT_TOKEN) as bot:
            member = await bot.get_chat_member(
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

        return {
            "subscribed": subscribed,
            "channel": CHANNEL
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not verify subscription. Check bot channel permissions."
        )
