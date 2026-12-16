
import os
import aiohttp
import hashlib
import re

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
        raise RuntimeError(f"D1 database error: {result}")

    return result["result"][0]


async def save_signal(chat_id, message_id, signal):
    columns = [
        "chat_id", "message_id", "symbol", "direction",
        "entry", "stop_loss"
    ] + [f"tp{i}" for i in range(1, 11)] + ["status"]

    placeholders = ", ".join(["?"] * len(columns))

    sql = (
        "INSERT OR IGNORE INTO processed_signals "
        f"({', '.join(columns)}) VALUES ({placeholders})"
    )

    values = [
        str(chat_id),
        str(message_id),
        signal["symbol"],
        signal["direction"],
        signal["entry"],
        signal["stop_loss"]
    ]

    values.extend(signal.get(f"tp{i}") for i in range(1, 11))
    values.append("RECEIVED")

    result = await run_query(sql, values)

    return result.get("meta", {}).get("changes", 0) == 1


async def save_lifecycle_event(
    chat_id,
    message_id,
    message_text,
    event_type,
    target_number=None,
    source="NEW_MESSAGE"
):
    message_hash = hashlib.sha256(
        message_text.encode("utf-8")
    ).hexdigest()

    sql = """
        INSERT OR IGNORE INTO lifecycle_events (
            chat_id, message_id, message_hash,
            event_type, target_number, message_text, source
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    result = await run_query(
        sql,
        [
            str(chat_id),
            str(message_id),
            message_hash,
            event_type,
            target_number,
            message_text,
            source
        ]
    )

    return result.get("meta", {}).get("changes", 0) == 1


async def match_lifecycle_event(
    chat_id,
    message_id,
    message_text,
    reply_to_message_id=None
):
    message_hash = hashlib.sha256(
        message_text.encode("utf-8")
    ).hexdigest()

    event = await run_query(
        """
        SELECT * FROM lifecycle_events
        WHERE chat_id = ?
          AND message_id = ?
          AND message_hash = ?
        LIMIT 1
        """,
        [str(chat_id), str(message_id), message_hash]
    )

    rows = event.get("results", [])

    if not rows:
        return {"status": "EVENT_NOT_FOUND"}

    identity_match = re.search(
        r"#?\s*([A-Z0-9]{1,15})\s*/?\s*USDT\b",
        message_text.upper()
    )

    symbol = (
        identity_match.group(1) + "USDT"
        if identity_match else None
    )

    direction = None

    if re.search(r"\b(SHORT|SELL)\b", message_text, re.I):
        direction = "SHORT"
    elif re.search(r"\b(LONG|BUY)\b", message_text, re.I):
        direction = "LONG"

    trade = None
    signal_message_id = None
    status = "UNMATCHED"
    reason = "No unique trade could be identified"

    # Strongest match: Telegram reply to the original signal.
    if reply_to_message_id:
        result = await run_query(
            """
            SELECT trade_id, signal_message_id, symbol, direction
            FROM trades
            WHERE chat_id = ?
              AND signal_message_id = ?
              AND status IN ('PENDING', 'OPEN')
            LIMIT 2
            """,
            [str(chat_id), str(reply_to_message_id)]
        )

        candidates = result.get("results", [])

        if len(candidates) == 1:
            trade = candidates[0]
            status = "MATCHED"
            reason = "Matched by Telegram reply"

        elif len(candidates) > 1:
            status = "AMBIGUOUS"
            reason = "Multiple trades found for replied signal"

        else:
            # Signal exists, but a trade may not have been created yet.
            signal_result = await run_query(
                """
                SELECT message_id
                FROM processed_signals
                WHERE chat_id = ? AND message_id = ?
                LIMIT 1
                """,
                [str(chat_id), str(reply_to_message_id)]
            )

            if signal_result.get("results"):
                status = "SIGNAL_MATCHED_NO_TRADE"
                signal_message_id = str(reply_to_message_id)
                reason = "Original signal found, but no active trade exists"
            else:
                reason = "Replied-to signal not found"

    # Second choice: unique active trade with explicit symbol.
    elif symbol:
        sql = """
            SELECT trade_id, signal_message_id, symbol, direction
            FROM trades
            WHERE chat_id = ?
              AND symbol = ?
              AND status IN ('PENDING', 'OPEN')
        """

        params = [str(chat_id), symbol]

        if direction:
            sql += " AND direction = ?"
            params.append(direction)

        sql += " LIMIT 2"

        result = await run_query(sql, params)
        candidates = result.get("results", [])

        if len(candidates) == 1:
            trade = candidates[0]
            status = "MATCHED"
            reason = "Unique active trade matched by symbol and direction"

        elif len(candidates) > 1:
            status = "AMBIGUOUS"
            reason = "Multiple active trades match this update"

        else:
            reason = "No active trade matches the supplied identity"

    # Store the match result. This does not change trade execution state.
    matched_trade_id = trade["trade_id"] if trade else None

    if trade:
        signal_message_id = trade["signal_message_id"]

    await run_query(
        """
        UPDATE lifecycle_events
        SET reply_to_message_id = ?,
            symbol = ?,
            matched_trade_id = ?,
            matched_signal_message_id = ?,
            match_status = ?,
            match_reason = ?
        WHERE chat_id = ?
          AND message_id = ?
          AND message_hash = ?
        """,
        [
            str(reply_to_message_id) if reply_to_message_id else None,
            symbol,
            matched_trade_id,
            signal_message_id,
            status,
            reason,
            str(chat_id),
            str(message_id),
            message_hash
        ]
    )

    return {
        "status": status,
        "trade_id": matched_trade_id,
        "signal_message_id": signal_message_id,
        "reason": reason
    }
