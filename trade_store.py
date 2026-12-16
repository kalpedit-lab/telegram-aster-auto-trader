
import os
import json
import uuid
import aiohttp

API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]
ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]

D1_URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/d1/database/{DATABASE_ID}/query"
)


async def run_query(sql, params=None):
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "sql": sql,
        "params": params or []
    }

    timeout = aiohttp.ClientTimeout(total=20)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(
            D1_URL,
            headers=headers,
            json=payload
        ) as response:
            response.raise_for_status()
            result = await response.json()

    if not result.get("success"):
        raise RuntimeError(f"D1 error: {result}")

    return result["result"][0]


async def get_trade(chat_id, message_id):
    result = await run_query(
        """
        SELECT * FROM trades
        WHERE chat_id = ? AND signal_message_id = ?
        LIMIT 1
        """,
        [str(chat_id), str(message_id)]
    )

    rows = result.get("results", [])
    return rows[0] if rows else None


async def create_trade(chat_id, message_id, signal):
    targets = [
        signal.get(f"tp{i}")
        for i in range(1, 11)
        if signal.get(f"tp{i}") is not None
    ]

    if not targets:
        raise ValueError("Trade requires at least one target")

    trade_id = str(uuid.uuid4())

    await run_query(
        """
        INSERT OR IGNORE INTO trades (
            trade_id,
            chat_id,
            signal_message_id,
            symbol,
            direction,
            entry_price,
            stop_loss,
            targets_json,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'PENDING')
        """,
        [
            trade_id,
            str(chat_id),
            str(message_id),
            signal["symbol"],
            signal["direction"],
            signal["entry"],
            signal["stop_loss"],
            json.dumps(targets)
        ]
    )

    # Return the existing record if this signal was already stored.
    trade = await get_trade(chat_id, message_id)

    if not trade:
        raise RuntimeError("Trade record could not be retrieved")

    return trade
