
import asyncio
import logging
import os

from telethon import TelegramClient, events
from config import ALLOWED_CHAT_ID

logging.basicConfig(level=logging.INFO)

api_id = int(os.getenv("TELEGRAM_API_ID", "0"))
api_hash = os.getenv("TELEGRAM_API_HASH", "")
session_string = os.getenv("TELEGRAM_SESSION", "")


async def main():
    if not api_id or not api_hash or not session_string:
        raise ValueError("Missing Telegram GitHub Secrets")

    client = TelegramClient(
        "telegram_aster",
        api_id,
        api_hash
    )

    await client.start(session=session_string)

    print("Telegram connected. Listening for messages...")

    @client.on(events.NewMessage(chats=ALLOWED_CHAT_ID, incoming=True))
    async def handler(event):
        print("\nNew message received!")
        print("Chat ID:", event.chat_id)
        print("Message ID:", event.id)
        print("Message text:")
        print(event.raw_text)

    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
