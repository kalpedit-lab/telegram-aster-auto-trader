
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

    async with aiohttp.ClientSession(
        timeout=aiohttp.ClientTimeout(total=20)
    ) as session:
        async with session.post(
            D1_URL,
            headers=headers,
            json={"sql": sql, "params": params or []}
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


async def get_trade_by_id(trade_id):
    result = await run_query(
        "SELECT * FROM trades WHERE trade_id = ? LIMIT 1",
        [trade_id]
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
            trade_id, chat_id, signal_message_id,
            symbol, direction, entry_price, stop_loss,
            targets_json, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'PENDING')
        """,
        [
            trade_id, str(chat_id), str(message_id),
            signal["symbol"], signal["direction"],
            signal["entry"], signal["stop_loss"],
            json.dumps(targets)
        ]
    )

    trade = await get_trade(chat_id, message_id)

    if not trade:
        raise RuntimeError("Trade record could not be retrieved")

    return trade


async def activate_trade(trade_id, original_quantity):
    if original_quantity <= 0:
        raise ValueError("Quantity must be positive")

    result = await run_query(
        """
        UPDATE trades
        SET original_quantity = ?,
            remaining_quantity = ?,
            status = 'OPEN',
            updated_at = CURRENT_TIMESTAMP
        WHERE trade_id = ? AND status = 'PENDING'
        """,
        [original_quantity, original_quantity, trade_id]
    )

    return result.get("meta", {}).get("changes", 0) == 1


async def record_target_execution(
    trade_id, target_number, close_quantity
):
    if target_number < 1 or target_number > 10:
        raise ValueError("Invalid target number")

    if close_quantity <= 0:
        raise ValueError("Close quantity must be positive")

    # Atomic update: only the next unexecuted target can be recorded.
    result = await run_query(
        """
        UPDATE trades
        SET remaining_quantity =
                MAX(0, remaining_quantity - ?),
            executed_targets_json =
                json_insert(
                    COALESCE(executed_targets_json, '[]'),
                    '$[#]',
                    ?
                ),
            status = CASE
                WHEN remaining_quantity <= ? + 0.0000000001
                THEN 'CLOSED'
                ELSE 'OPEN'
            END,
            updated_at = CURRENT_TIMESTAMP
        WHERE trade_id = ?
          AND status = 'OPEN'
          AND remaining_quantity + 0.0000000001 >= ?
          AND json_array_length(
                COALESCE(executed_targets_json, '[]')
              ) = ?
        """,
        [
            close_quantity,
            target_number,
            close_quantity,
            trade_id,
            close_quantity,
            target_number - 1
        ]
    )

    return result.get("meta", {}).get("changes", 0) == 1
