
import asyncio
import os

from telethon import TelegramClient, utils
from telethon.sessions import StringSession

from config import ALLOWED_CHAT_ID


async def main():
    api_id = int(os.environ["TELEGRAM_API_ID"])
    api_hash = os.environ["TELEGRAM_API_HASH"]
    session_string = os.environ["TELEGRAM_SESSION"]

    client = TelegramClient(
        StringSession(session_string),
        api_id,
        api_hash
    )

    try:
        await client.connect()

        if not await client.is_user_authorized():
            raise RuntimeError("Telegram session is not authorized")

        print("Telegram login: SUCCESS")

        dialogs = await client.get_dialogs(limit=None)

        target = next(
            (
                dialog for dialog in dialogs
                if utils.get_peer_id(dialog.entity) == ALLOWED_CHAT_ID
            ),
            None
        )

        if target is None:
            raise RuntimeError(
                "Signal group not found. Check that your Telegram "
                "account has joined the configured group."
            )

        print("Signal group access: SUCCESS")
        print("Group ID:", ALLOWED_CHAT_ID)
        print("Telegram test completed.")

    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
