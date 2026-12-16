
import asyncio
import os
import logging

from telethon import TelegramClient, events
from telethon.sessions import StringSession

from config import ALLOWED_CHAT_ID
from signal_parser import parse_signal
from d1_store import save_signal

logging.basicConfig(level=logging.INFO)


async def main():
    api_id = int(os.environ["TELEGRAM_API_ID"])
    api_hash = os.environ["TELEGRAM_API_HASH"]
    session_string = os.environ["TELEGRAM_SESSION"]

    client = TelegramClient(
        StringSession(session_string),
        api_id,
        api_hash
    )

    await client.connect()

    if not await client.is_user_authorized():
        raise RuntimeError("Telegram session is not authorized")

    print("Telegram connected.")
    print("Listening for new signals...")

    @client.on(events.NewMessage(chats=ALLOWED_CHAT_ID, incoming=True))
    async def handler(event):
        message_id = str(event.message.id)
        chat_id = str(event.chat_id)
        message = event.raw_text or ""

        signal = parse_signal(message)

        if not signal:
            print("Not a new valid signal. Ignored.")
            return

        print("Valid signal detected:", signal["symbol"])

        try:
            saved = await save_signal(chat_id, message_id, signal)

            if saved:
                print("SIGNAL SAVED TO CLOUDFLARE D1:", message_id)
            else:
                print("DUPLICATE SIGNAL IGNORED:", message_id)

        except Exception:
            logging.exception("Failed to save signal to D1")

    try:
        await client.run_until_disconnected()
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
