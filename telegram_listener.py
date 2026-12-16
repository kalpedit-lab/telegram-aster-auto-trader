
import asyncio
import os
import logging

from telethon import TelegramClient, events
from telethon.sessions import StringSession

from config import ALLOWED_CHAT_ID
from signal_parser import parse_signal
from signal_store import (
    load_processed,
    is_duplicate,
    mark_processed
)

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

    processed_ids = load_processed()

    await client.connect()

    if not await client.is_user_authorized():
        raise RuntimeError("Telegram session is not authorized")

    print("Telegram connected.")
    print("Listening for new signals...")

    @client.on(events.NewMessage(chats=ALLOWED_CHAT_ID, incoming=True))
    async def handler(event):
        message_id = str(event.message.id)
        message = event.raw_text or ""

        if is_duplicate(message_id, processed_ids):
            print("Duplicate message ignored:", message_id)
            return

        signal = parse_signal(message)

        if signal:
            print("VALID SIGNAL DETECTED:")
            print(signal)

            # Mark only after successful parsing.
            mark_processed(message_id, processed_ids)
        else:
            print("Not a new valid signal. Ignored.")

    try:
        await client.run_until_disconnected()
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
